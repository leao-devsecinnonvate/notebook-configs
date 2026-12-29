import os
import platform
import re
import shutil
import subprocess
import time
import sys
from pathlib import Path as P

NA = "indisponível"
BASE = P(__file__).parent


def read(path):
  try:
    return P(path).read_text(errors="replace").strip() or NA
  except OSError:
    return NA


def run(*args):
  try:
    return subprocess.check_output(args, stderr=subprocess.DEVNULL, timeout=15,
                                   env=dict(PATH=os.environ["PATH"], LC_ALL="C"),
                                   text=True, errors="replace").strip()
  except (OSError, subprocess.SubprocessError):
    return None


def packages():
  result = {}
  for name, command in {
      "APT/dpkg": ["dpkg-query", "-W", "-f=${db:Status-Status} ${binary:Package} ${Version}\\n"],

      "Flatpak": ["flatpak", "list", "--columns=application,version"]}.items():
    output = run(*command)
    items = {}
    if output is not None:
      for line in output.splitlines():
        parts = line.split()
        if name == "APT/dpkg":
          if parts[:1] != ["installed"]:
            continue
          parts = parts[1:]
        if parts:
          items[parts[0]] = parts[1] if len(parts) > 1 else NA
    result[name] = items if output is not None else {"Consulta": NA}
  snaps = {}
  for link in P("/snap").glob("*/current"):
    if link.is_symlink() and link.parent.name != "bin":
      snaps[link.parent.name] = "rev. "+link.readlink().name
  result["Snap"] = snaps or {"Consulta": NA}
  python = {}
  for folder in sys.path:
    if folder.endswith(("site-packages", "dist-packages")):
      for entry in P(folder).glob("*.*-info"):
        name, _, version = entry.stem.partition("-")
        python[name] = version or NA
  result["pip / Python"] = python
  modules = {}
  roots = {P("/usr/local/lib/node_modules"), P("/usr/lib/node_modules"),
           P.home()/".npm-global/lib/node_modules"}
  if shutil.which("node"):
    roots.add(P(shutil.which("node")).resolve().parents[1]/"lib/node_modules")
  roots.update((P.home()/".nvm/versions/node").glob("*/lib/node_modules"))
  for root in roots:
    for pattern in ("*/package.json", "@*/*/package.json"):
      for entry in root.glob(pattern):
        modules[str(entry.parent.relative_to(root))] = "instalado"
  result["npm global"] = modules
  return result


def inventory():
  dmi = P("/sys/class/dmi/id")
  cpu = re.search(r"model name\s*:\s*(.+)", read("/proc/cpuinfo"))
  data = {
    "Sistema": {"Distribuição": platform.freedesktop_os_release()["PRETTY_NAME"],
                "Kernel": platform.release(), "Arquitetura": platform.machine(),
                "CPU": cpu[1] if cpu else NA, "CPUs lógicas": os.cpu_count(),
                "RAM KiB": read("/proc/meminfo").split()[1]},
    "Firmware": {k: read(dmi/k) for k in ("sys_vendor", "product_name", "board_name",
                                           "bios_vendor", "bios_version", "bios_date")},
    "Segurança": {"AppArmor": read("/sys/module/apparmor/parameters/enabled"),
                  "Secure Boot": run("mokutil", "--sb-state") or NA,
                  "TPM": "detectado" if P("/sys/class/tpm/tpm0").exists() else NA,
                  "Bloqueio do kernel": read("/sys/kernel/security/lockdown"),
                  "UFW configurado": next((s[8:] for s in read("/etc/ufw/ufw.conf").splitlines()
                                            if s in ("ENABLED=yes", "ENABLED=no")), NA)},
    "Ferramentas": dict(line.split("\t", 1) for line in
                        (run("bash", str(BASE/"platform.sh")) or "Consulta\t"+NA).splitlines()),
    "Rede": {}, "USB": {}, "PCI": {}, "Armazenamento": {}, "Monitores": {}
  }
  data["Energia"] = {}
  for battery in P("/sys/class/power_supply").glob("BAT*"):
    for field in ("manufacturer", "model_name", "technology", "energy_full_design", "energy_full", "cycle_count"):
      data["Energia"][battery.name+" "+field] = read(battery/field)
  data["Áudio"] = {d.name: read(d/"id") for d in P("/sys/class/sound").glob("card*")}
  data["Câmeras"] = {d.name: read(d/"name") for d in P("/sys/class/video4linux").glob("video*")}
  data["Entrada"] = {d.name: read(d/"name") for d in P("/sys/class/input").glob("input*")}
  for drive in P("/sys/class/nvme").glob("nvme*"):
    data["Firmware"][drive.name] = read(drive/"firmware_rev")
  for dev in sorted(P("/sys/class/net").glob("*")):
    data["Rede"][dev.name] = f"{read(dev/'operstate')} · MTU {read(dev/'mtu')} · tipo {read(dev/'type')}"
  for dev in P("/sys/bus/usb/devices").glob("*"):
    if (dev/"idVendor").exists():
      data["USB"][dev.name] = f"{read(dev/'idVendor')}:{read(dev/'idProduct')} {read(dev/'product')}"
  for dev in P("/sys/class/drm").glob("*/status"):
    data["Monitores"][dev.parent.name] = read(dev)
  for section, command in [("PCI", ["lspci", "-nn"]),
                           ("Armazenamento", ["lsblk", "-e", "7", "-nro", "NAME,TYPE,SIZE,FSTYPE,MODEL"])]:
    for line in (run(*command) or "Consulta "+NA).splitlines():
      key, _, value = line.partition(" ")
      data[section][key] = value
  data["Firmware"]["Driver NVIDIA"] = read("/proc/driver/nvidia/version").splitlines()[0]
  for card in P("/proc/driver/nvidia/gpus").glob("*/information"):
    with card.open() as source:
      for line in source:
        if line.startswith("Model:"):
          data["Sistema"]["GPU "+card.parent.name] = line.split(":", 1)[1].strip()
          break
  data.update(packages())
  return data


def ticks():
  values = list(map(int, read("/proc/stat").splitlines()[0].split()[1:9]))
  return sum(values), sum(values[3:5])


def metrics():
  total, idle = ticks()
  time.sleep(.3)
  end, rest = ticks()
  mem = {k: int(v) for k, v in re.findall(r"(MemTotal|MemAvailable):\s+(\d+)", read("/proc/meminfo"))}
  out = {"CPU %": round(100*(1-(rest-idle)/max(end-total, 1)), 1),
         "RAM %": round(100*(1-mem["MemAvailable"]/mem["MemTotal"]), 1),
         "Bateria": NA, "Temperatura °C": NA, "NVIDIA": NA}
  for mount in ("/", "/home", "/boot"):
    if os.path.ismount(mount):
      disk = shutil.disk_usage(mount)
      if disk.total:
        out["Disco "+mount+" %"] = round(100*disk.used/disk.total, 1)
        out["Livre "+mount+" GiB"] = round(disk.free/2**30, 1)
  for bat in P("/sys/class/power_supply").glob("BAT*"):
    out["Bateria"] = f"{read(bat/'capacity')}% · {read(bat/'status')}"
  for zone in P("/sys/class/thermal").glob("thermal_zone*"):
    value = read(zone/"temp")
    if value.isdigit():
      out.pop("Temperatura °C", None)
      out[f"{read(zone/'type')} {zone.name} °C"] = int(value)/1000
  for sensor in sorted(P("/sys/class/hwmon").glob("*/temp*_input")):
    value = read(sensor)
    if value.lstrip("-").isdigit():
      out.pop("Temperatura °C", None)
      out[f"{read(sensor.parent/'name')} {sensor.parent.name} {sensor.stem[:-6]} °C"] = int(value)/1000
  gpu = run("nvidia-smi", "--query-gpu=name,temperature.gpu,utilization.gpu,memory.used,memory.total",
            "--format=csv,noheader,nounits")
  if gpu:
    out["NVIDIA"] = gpu + " (modelo, °C, uso %, MiB usados, MiB totais)"
  return out
