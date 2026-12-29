import argparse
import fcntl
import json
import os
import subprocess
import tempfile
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from collect import BASE, inventory, metrics

ROOT = BASE.parent/"local/inventory"
HISTORY = ROOT/"history"


def write(path, value):
  if not isinstance(value, str):
    value = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)
  with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as output:
    output.write(value)
  os.replace(output.name, path)


def load(path):
  return json.loads(path.read_text())


def changes(old, new):
  result = {}
  for group in sorted(old.keys() | new.keys()):
    before, after = old.get(group, {}), new.get(group, {})
    for key in sorted(before.keys() | after.keys()):
      if before.get(key) != after.get(key):
        result[f"{group} / {key}"] = f"{before.get(key, '∅')} → {after.get(key, '∅')}"
  return result


def render(snapshot, sample, delta):
  title = f"Inventário · {snapshot['data']} | Métricas · {sample['data']}"
  md = ["# "+title]
  blocks = []
  for i, (name, values) in enumerate({"Última coleta": sample["dados"], "Alterações": delta,
                                       **snapshot["dados"]}.items()):
    md.append("## "+name)
    rows = []
    for key, value in sorted(values.items()):
      k, v = escape(str(key)), escape(str(value))
      md.append("    "+(k+" = "+v).replace("\n", " "))
      rows.append(f"<div><dt>{k}</dt><dd>{v}</dd></div>")
    body = "<dl>"+''.join(rows)+"</dl>" if rows else "<p>Sem registros</p>"
    blocks.append(f'<details {"open" if i < 2 else ""}><summary>{escape(name)} ({len(rows)})</summary>{body}</details>')
  write(ROOT/"report.md", "\n\n".join(md))
  write(ROOT/"dashboard.html", (BASE/"page.html").read_text().replace("TITLE", escape(title)).replace("BLOCKS", "".join(blocks)))


def main():
  parser = argparse.ArgumentParser()
  parser.add_argument("action", choices="update metrics status diff report dashboard".split())
  action = parser.parse_args().action
  if action == "dashboard":
    page = ROOT/"dashboard.html"
    if not page.exists():
      parser.error("Execute inventory update primeiro")
    return subprocess.call(["firefox", page.as_uri()])
  if action in ("update", "metrics"):
    HISTORY.mkdir(parents=True, exist_ok=True)
  if not HISTORY.exists():
    parser.error("Execute inventory update primeiro")
  with (ROOT/".lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    files = sorted(HISTORY.glob("*.json"))
    sample = ROOT/"metrics.json"
    if action == "update":
      data = inventory()
      now = datetime.now(timezone.utc)
      path = HISTORY/(now.strftime("%Y%m%dT%H%M%S%fZ.json"))
      write(path, {"data": now.isoformat(timespec="seconds"), "dados": data})
      files.append(path)
    if action in ("update", "metrics"):
      values = metrics()
      write(sample, {"data": datetime.now().astimezone().isoformat(timespec="seconds"), "dados": values})
      if not files:
        return 0
    if not files or not sample.exists():
      parser.error("Execute inventory update primeiro")
    latest, current = load(files[-1]), load(sample)
    if action == "status":
      print("Snapshots", len(files), "| Último", latest["data"], "| Métricas", current["data"])
      print(json.dumps(current["dados"], ensure_ascii=False, indent=2))
      return 0
    delta = changes(load(files[-2])["dados"], latest["dados"]) if len(files)>1 else {"Histórico": "Primeira coleta"}
    if action == "diff":
      print(json.dumps(delta, ensure_ascii=False, indent=2))
      return 0
    if action != "metrics":
      write(ROOT/"inventory.json", latest)
      write(ROOT/"diff.json", delta)
    render(latest, current, delta)
    print(ROOT/"report.md")
  return 0


if __name__ == "__main__":
  try:
    raise SystemExit(main())
  except (OSError, ValueError, KeyError) as error:
    raise SystemExit(f"Falha no inventário ({type(error).__name__}). Consulte a recuperação no README.")
