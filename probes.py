"""Målinger for wifi_diagnose.

Kun læsning og måling: kører systemets egne kommandoer (netsh, system_profiler,
ping, arp ...) og almindelige netværksforespørgsler. Intet ændres, og ingen
adgangskoder gættes. Alt forbliver på computeren.
"""
import csv
import io
import math
import os
import platform
import random
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, wait

SYSTEM = platform.system()  # Darwin, Windows, Linux
DEMO = False
def _data_dir():
    """Som script: mappen data/ ved siden af programmet (som hidtil).
    Som exe (PyInstaller): en fast mappe pr. bruger, så data overlever opdateringer og exe'en kan ligge hvor som helst."""
    if not getattr(sys, "frozen", False):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    if SYSTEM == "Windows":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~\\AppData\\Local")
    elif SYSTEM == "Darwin":
        base = os.path.expanduser("~/Library/Application Support")
    else:
        base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(base, "WifiSurvey")


DATA_DIR = _data_dir()

# Testservere til hastighedsmåling. Prøves i rækkefølge; den foretrukne først.
SPEED_SERVERS = {
    "cloudflare": {"name": "Cloudflare", "down": "https://speed.cloudflare.com/__down?bytes=25000000",
                   "up": "https://speed.cloudflare.com/__up"},
    "dotsrc": {"name": "Aalborg Universitet (dotsrc.org, DK)", "down": "https://mirrors.dotsrc.org/archlinux/iso/latest/archlinux-x86_64.iso", "up": None},
    "one": {"name": "one.com (mirror.one.com, DK)", "down": "https://mirror.one.com/debian/ls-lR.gz", "up": None},
    "ovh": {"name": "OVH (proof.ovh.net)", "down": "https://proof.ovh.net/files/1Gb.dat", "up": None},
}
SPEED_PREF = "auto"
# Cloudflare afviser Pythons standard-identitet (403), så testkald præsenterer sig som en almindelig browser (valgt af brugeren).
SPEED_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
                 "Origin": "https://speed.cloudflare.com", "Referer": "https://speed.cloudflare.com/", "Accept": "*/*"}


# ----------------------------------------------------------------- hjælpere
def run(cmd, timeout=10):
    try:
        kw = {}
        if SYSTEM == "Windows":
            kw["creationflags"] = 0x08000000  # intet konsolvindue
        p = subprocess.run(cmd, capture_output=True, timeout=timeout, **kw)
        raw = p.stdout + b"\n" + p.stderr
    except Exception:
        return ""
    enc = "cp850" if SYSTEM == "Windows" else "utf-8"
    return raw.decode(enc, errors="replace")


def num(s):
    try:
        return float(str(s).replace(",", ".").strip())
    except Exception:
        return None


def _kv(line):
    if ":" not in line:
        return None
    k, v = line.split(":", 1)
    return k.strip().lower(), v.strip()


def band_from_channel(ch):
    if ch is None:
        return None
    return "2.4" if ch <= 14 else "5"


def norm_mac(mac):
    parts = re.split(r"[:\-]", mac.strip().lower())
    if len(parts) != 6:
        return None
    return ":".join(p.zfill(2) for p in parts)


# ------------------------------------------------------------ wifi: parsere
def parse_netsh_interfaces(text):
    d = {}
    for line in text.splitlines():
        kv = _kv(line)
        if not kv or not kv[1]:
            continue
        k, v = kv
        if k == "ssid":
            d["ssid"] = v
        elif "bssid" in k:
            d["bssid"] = norm_mac(v) or v
        elif k == "signal":
            m = re.search(r"(\d+)", v)
            if m:
                pct = int(m.group(1))
                d["signal_pct"] = pct
                d["rssi"] = round(pct / 2 - 100)
        elif k in ("channel", "kanal"):
            m = re.search(r"(\d+)", v)
            if m:
                d["channel"] = int(m.group(1))
        elif k.startswith(("radio type", "radiotype")):
            d["phy"] = v
        elif k.startswith(("receive rate", "modtagehastighed")):
            d["rx"] = num(v)
        elif k.startswith(("transmit rate", "overf", "sendehastighed")):
            d["tx"] = num(v)
        elif k.startswith(("authentication", "godkendelse")):
            d["security"] = v
        elif k in ("state", "tilstand"):
            d["connected"] = v.lower() in ("connected", "forbundet")
    if "ssid" in d and "connected" not in d:
        d["connected"] = True
    d["rate"] = d.get("rx") or d.get("tx")
    d["band"] = band_from_channel(d.get("channel"))
    return d


def parse_netsh_networks(text):
    nets, ssid, cur = [], None, None
    for line in text.splitlines():
        kv = _kv(line)
        if not kv:
            continue
        k, v = kv
        if re.fullmatch(r"ssid \d+", k):
            ssid = v
        elif re.fullmatch(r"bssid \d+", k):
            cur = {"ssid": ssid, "bssid": norm_mac(v) or v}
            nets.append(cur)
        elif cur is not None and k == "signal":
            m = re.search(r"(\d+)", v)
            if m:
                cur["rssi"] = round(int(m.group(1)) / 2 - 100)
        elif cur is not None and k in ("channel", "kanal"):
            m = re.search(r"(\d+)", v)
            if m:
                cur["channel"] = int(m.group(1))
                cur["band"] = band_from_channel(cur["channel"])
    return nets


def parse_airport_I(text):
    d = {}
    for line in text.splitlines():
        kv = _kv(line)
        if not kv:
            continue
        k, v = kv
        if k == "agrctlrssi":
            d["rssi"] = int(num(v))
        elif k == "agrctlnoise":
            d["noise"] = int(num(v))
        elif k == "lasttxrate":
            d["rate"] = num(v)
        elif k == "bssid":
            d["bssid"] = norm_mac(v) or v
        elif k == "ssid":
            d["ssid"] = v
        elif k == "channel":
            m = re.match(r"(\d+)", v)
            if m:
                d["channel"] = int(m.group(1))
        elif k == "link auth":
            d["security"] = v
    d["connected"] = "rssi" in d
    d["band"] = band_from_channel(d.get("channel"))
    return d


def _profiler_entry(e):
    out = {"ssid": e.get("ssid")}
    m = re.match(r"(\d+)", e.get("Channel", ""))
    if m:
        out["channel"] = int(m.group(1))
    if "5GHz" in e.get("Channel", ""):
        out["band"] = "5"
    elif "2GHz" in e.get("Channel", ""):
        out["band"] = "2.4"
    elif "6GHz" in e.get("Channel", ""):
        out["band"] = "6"
    else:
        out["band"] = band_from_channel(out.get("channel"))
    m = re.match(r"(-?\d+)\s*dBm\s*/\s*(-?\d+)\s*dBm", e.get("Signal / Noise", ""))
    if m:
        out["rssi"], out["noise"] = int(m.group(1)), int(m.group(2))
    if e.get("Transmit Rate"):
        out["rate"] = num(e["Transmit Rate"])
    if e.get("Security"):
        out["security"] = e["Security"]
    if e.get("PHY Mode"):
        out["phy"] = e["PHY Mode"]
    return out


def parse_system_profiler_airport(text):
    """Returnerer (nuværende, nærliggende). Indrykningsbaseret."""
    cur, nearby = {}, []
    sec, sec_ind, name_ind, entry = None, -1, -1, None

    def flush():
        nonlocal entry
        if entry is not None:
            item = _profiler_entry(entry)
            if sec == "cur":
                cur.update(item)
            elif sec == "other":
                nearby.append(item)
        entry = None

    for line in text.splitlines():
        if not line.strip():
            continue
        ind = len(line) - len(line.lstrip(" "))
        s = line.strip()
        if s in ("Current Network Information:", "Other Local Wi-Fi Networks:"):
            flush()
            sec = "cur" if s.startswith("Current") else "other"
            sec_ind = ind
            continue
        if sec is None:
            continue
        if ind <= sec_ind:
            flush()
            sec = None
            continue
        if s.endswith(":") and (entry is None or ind <= name_ind):
            flush()
            entry = {"ssid": s[:-1]}
            name_ind = ind
        elif entry is not None and ":" in s:
            k, v = s.split(":", 1)
            entry[k.strip()] = v.strip()
    flush()
    if cur:
        cur["connected"] = True
    return cur, nearby


def parse_iw_link(text):
    d = {}
    if "Not connected" in text:
        return {"connected": False}
    m = re.search(r"Connected to ([0-9a-f:]{17})", text, re.I)
    if m:
        d["bssid"] = m.group(1).lower()
    m = re.search(r"SSID:\s*(.+)", text)
    if m:
        d["ssid"] = m.group(1).strip()
    m = re.search(r"freq:\s*(\d+)", text)
    if m:
        f = int(m.group(1))
        d["band"] = "2.4" if f < 3000 else ("5" if f < 5900 else "6")
        d["channel"] = (f - 2407) // 5 if f < 3000 else (f - 5000) // 5
    m = re.search(r"signal:\s*(-?\d+)", text)
    if m:
        d["rssi"] = int(m.group(1))
    m = re.search(r"(?:rx|tx) bitrate:\s*([\d.]+)", text)
    if m:
        d["rate"] = float(m.group(1))
    d["connected"] = "rssi" in d
    return d


# ------------------------------------------------------------- wifi: kilder
_mac_cache = {"t": 0, "val": None}
_mac_lock = threading.Lock()


def _wifi_mac():
    """macOS: system_profiler er langsom (1-3 s), så resultatet cachelagres kortvarigt."""
    with _mac_lock:
        if _mac_cache["val"] and time.time() - _mac_cache["t"] < 1.2:
            return _mac_cache["val"]
        airport = "/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport"
        wifi, nearby = {}, []
        if os.path.exists(airport):
            wifi = parse_airport_I(run([airport, "-I"], 5))
        if not wifi.get("connected"):
            wifi, nearby = parse_system_profiler_airport(run(["system_profiler", "SPAirPortDataType"], 15))
        if wifi.get("ssid") in ("<redacted>", "redacted"):
            wifi["restricted"] = True
        _mac_cache.update(t=time.time(), val=(wifi, nearby))
        return wifi, nearby


def wifi_reason(text, d):
    """Hvorfor Wi-Fi-signalet ikke kan læses: "location", "noadapter", "off" eller None."""
    if d.get("rssi") is not None:
        return None
    t = (text or "").lower()
    if "location" in t or "placering" in t or "privacy-location" in t or d.get("restricted"):
        return "location"
    if "no wireless interface" in t or "ingen trådløs" in t or "wlansvc" in t:
        return "noadapter"
    return "off"


def get_wifi():
    if DEMO:
        return demo_wifi()
    raw = ""
    try:
        if SYSTEM == "Windows":
            raw = run(["netsh", "wlan", "show", "interfaces"], 8)
            d = parse_netsh_interfaces(raw)
        elif SYSTEM == "Darwin":
            d = _wifi_mac()[0]
        else:
            iface = ""
            m = re.search(r"Interface\s+(\S+)", run(["iw", "dev"], 5))
            if m:
                iface = m.group(1)
            d = parse_iw_link(run(["iw", "dev", iface, "link"], 5)) if iface else {}
    except Exception as e:  # aldrig lad en måling vælte serveren
        return {"connected": False, "error": str(e), "system": SYSTEM}
    d = d or {}
    d.setdefault("connected", False)
    r = wifi_reason(raw, d)
    if r:
        d["reason"] = r
    d["system"] = SYSTEM
    d["t"] = time.time()
    return d


def freq_to_channel(khz):
    """Centerfrekvens i kHz til (kanal, bånd)."""
    f = (khz or 0) / 1000
    if 2400 <= f <= 2500:
        return (14 if round(f) == 2484 else round((f - 2407) / 5)), "2.4"
    if 5900 < f <= 7200:
        return round((f - 5950) / 5), "6"
    if 4900 <= f <= 5900:
        return round((f - 5000) / 5), "5"
    return None, None


def _nearby_wlanapi(scan_wait=4.0):
    """Beder Windows om en frisk scanning (WlanScan) og læser listen over access points (WlanGetNetworkBssList).
    netsh viser kun Windows' gemte liste, som kan være gammel eller tom, mens man er forbundet."""
    import ctypes
    from ctypes import wintypes as W

    class GUID(ctypes.Structure):
        _fields_ = [("d1", W.DWORD), ("d2", W.WORD), ("d3", W.WORD), ("d4", ctypes.c_ubyte * 8)]

    class IFACE(ctypes.Structure):
        _fields_ = [("guid", GUID), ("desc", ctypes.c_wchar * 256), ("state", ctypes.c_int)]

    class IFLIST(ctypes.Structure):
        _fields_ = [("n", W.DWORD), ("idx", W.DWORD), ("items", IFACE * 1)]

    class SSID(ctypes.Structure):
        _fields_ = [("len", W.ULONG), ("ssid", ctypes.c_ubyte * 32)]

    class BSS(ctypes.Structure):
        _fields_ = [("ssid", SSID), ("phy_id", W.ULONG), ("bssid", ctypes.c_ubyte * 6), ("bss_type", ctypes.c_int),
                    ("phy_type", ctypes.c_int), ("rssi", W.LONG), ("quality", W.ULONG), ("in_reg", ctypes.c_ubyte),
                    ("beacon", W.USHORT), ("ts", ctypes.c_ulonglong), ("host_ts", ctypes.c_ulonglong), ("cap", W.USHORT),
                    ("freq", W.ULONG), ("rate_len", W.ULONG), ("rates", W.USHORT * 126), ("ie_off", W.ULONG), ("ie_size", W.ULONG)]

    class BSSLIST(ctypes.Structure):
        _fields_ = [("size", W.DWORD), ("n", W.DWORD), ("items", BSS * 1)]

    api = ctypes.windll.wlanapi
    h, ver = W.HANDLE(), W.DWORD()
    if api.WlanOpenHandle(2, None, ctypes.byref(ver), ctypes.byref(h)) != 0:
        raise OSError("WlanOpenHandle")
    out = []
    try:
        ifl = ctypes.POINTER(IFLIST)()
        if api.WlanEnumInterfaces(h, None, ctypes.byref(ifl)) != 0:
            raise OSError("WlanEnumInterfaces")
        n = ifl.contents.n
        ifaces = ctypes.cast(ctypes.byref(ifl.contents.items), ctypes.POINTER(IFACE * n)).contents if n else []
        guids = [GUID.from_buffer_copy(i.guid) for i in ifaces]
        api.WlanFreeMemory(ifl)
        if scan_wait:
            for g in guids:
                api.WlanScan(h, ctypes.byref(g), None, None, None)
            if guids:
                time.sleep(scan_wait)
        for g in guids:
            bl = ctypes.POINTER(BSSLIST)()
            rc = api.WlanGetNetworkBssList(h, ctypes.byref(g), None, 3, False, None, ctypes.byref(bl))
            if rc != 0:
                if rc == 5:
                    raise PermissionError("location")
                continue
            m = bl.contents.n
            items = ctypes.cast(ctypes.byref(bl.contents.items), ctypes.POINTER(BSS * m)).contents if m else []
            for b in items:
                ch, band = freq_to_channel(b.freq)
                out.append({"ssid": bytes(b.ssid.ssid[:min(32, b.ssid.len)]).decode("utf-8", "replace"),
                            "bssid": ":".join("%02x" % x for x in b.bssid), "rssi": int(b.rssi), "channel": ch, "band": band})
            api.WlanFreeMemory(bl)
    finally:
        api.WlanCloseHandle(h, None)
    return out


NEARBY_REASON = {"r": None}


def get_nearby(scan=False):
    """Access points i nærheden. scan=True beder først Windows om en frisk scanning (tager cirka 4 sekunder)."""
    NEARBY_REASON["r"] = None
    if DEMO:
        return demo_nearby()
    try:
        if SYSTEM == "Windows":
            try:
                nets = _nearby_wlanapi(4.0 if scan else 0)
                if nets:
                    return nets
            except PermissionError:
                NEARBY_REASON["r"] = "location"
                return []
            except Exception:
                pass
            return parse_netsh_networks(run(["netsh", "wlan", "show", "networks", "mode=bssid"], 12))
        if SYSTEM == "Darwin":
            return _wifi_mac()[1]
    except Exception:
        pass
    return []


# --------------------------------------------------------------------- ping
PING_RE = re.compile(r"(?:time|tid|zeit|temps)\s*[=<]\s*([\d.,]+)\s*ms", re.I)


def parse_ping(text):
    m = PING_RE.search(text)
    return num(m.group(1)) if m else None


def ping_once(host, timeout=1.0):
    if DEMO:
        return demo_ping(host)
    ms = int(timeout * 1000)
    if SYSTEM == "Windows":
        cmd = ["ping", "-n", "1", "-w", str(ms), host]
    elif SYSTEM == "Darwin":
        cmd = ["ping", "-c", "1", "-W", str(ms), host]
    else:
        cmd = ["ping", "-c", "1", "-W", str(max(1, int(round(timeout)))), host]
    return parse_ping(run(cmd, timeout + 2))


def tcp_ping(host="1.1.1.1", port=443, timeout=1.5):
    if DEMO:
        return demo_ping(host)
    t = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            pass
    except Exception:
        return None
    return round((time.perf_counter() - t) * 1000, 1)


def ping_series(host, n=8, gap=0.12, tcp=False):
    vals, lost = [], 0
    for _ in range(n):
        ms = tcp_ping(host) if tcp else ping_once(host)
        if ms is None:
            lost += 1
        else:
            vals.append(ms)
        time.sleep(gap)
    out = {"host": host, "n": n, "loss": round(100 * lost / n, 1)}
    if vals:
        avg = sum(vals) / len(vals)
        out.update(avg=round(avg, 1), min=round(min(vals), 1), max=round(max(vals), 1),
                   jitter=round(sum(abs(v - avg) for v in vals) / len(vals), 1))
    return out


_NET_TARGETS = (("8.8.8.8", False), ("8.8.8.8", True), ("1.1.1.1", True), ("9.9.9.9", True), ("1.1.1.1", False))
_net_good = None


def net_latency():
    """Én hurtig svartidsmåling til internettet. Husker det mål, der virkede sidst."""
    global _net_good
    if DEMO:
        return demo_ping("1.1.1.1")
    order = list(_NET_TARGETS)
    if _net_good in order:
        order.remove(_net_good)
        order.insert(0, _net_good)
    for host, tcp in order:
        ms = tcp_ping(host) if tcp else ping_once(host, 1.5)
        if ms is not None:
            _net_good = (host, tcp)
            return ms
    return None


def internet_series(n=8):
    """Svartid til internettet. Prøver flere mål og metoder, fordi kunders firewalls ofte blokerer
    enkelte (fx 1.1.1.1). Det første mål, der svarer, bruges til hele serien."""
    if DEMO:
        return ping_series("1.1.1.1", n, 0.12, True)
    tried = []
    for host, tcp in _NET_TARGETS:
        probe = tcp_ping(host) if tcp else ping_once(host, 1.5)
        label = host + (" (TCP 443)" if tcp else " (ping)")
        if probe is None:
            tried.append(label)
            continue
        out = ping_series(host, n, 0.12, tcp)
        out["via"] = label
        return out
    out = ping_series("8.8.8.8", 3, 0.1, True)  # alt blokeret: giv et ærligt 100 % tab
    out["via"] = None
    out["tried"] = tried
    return out


# ------------------------------------------------------------ gateway/lokalt
def parse_gateway(text):
    if SYSTEM == "Windows":
        m = re.search(r"0\.0\.0\.0\s+0\.0\.0\.0\s+(\d+\.\d+\.\d+\.\d+)", text)
    elif SYSTEM == "Darwin":
        m = re.search(r"gateway:\s*(\d+\.\d+\.\d+\.\d+)", text)
    else:
        m = re.search(r"default via (\d+\.\d+\.\d+\.\d+)", text)
    return m.group(1) if m else None


def get_gateway():
    if DEMO:
        return "192.168.1.1"
    if SYSTEM == "Windows":
        return parse_gateway(run(["route", "print", "-4", "0.0.0.0"], 6))
    if SYSTEM == "Darwin":
        return parse_gateway(run(["route", "-n", "get", "default"], 6))
    return parse_gateway(run(["ip", "route", "show", "default"], 6))


def get_local_ip():
    if DEMO:
        return "192.168.1.50"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))  # sender ingen pakker
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


# --------------------------------------------------------------- hastighed
def _download(seconds, threads, url):
    deadline = time.time() + seconds
    warm = time.time() + 1.0
    lock = threading.Lock()
    total = {"b": 0, "t0": None}

    def worker():
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=SPEED_HEADERS), timeout=8) as r:
                    while time.time() < deadline:
                        chunk = r.read(65536)
                        if not chunk:
                            break
                        now = time.time()
                        if now >= warm:
                            with lock:
                                if total["t0"] is None:
                                    total["t0"] = now
                                total["b"] += len(chunk)
            except Exception:
                time.sleep(0.2)

    ts = [threading.Thread(target=worker, daemon=True) for _ in range(threads)]
    [t.start() for t in ts]
    [t.join(seconds + 10) for t in ts]
    if not total["t0"] or total["b"] == 0:
        return None
    return round(total["b"] * 8 / 1e6 / max(0.5, time.time() - total["t0"]), 1)


def speed_order():
    keys = list(SPEED_SERVERS)
    if SPEED_PREF in keys:
        keys.remove(SPEED_PREF)
        keys.insert(0, SPEED_PREF)
    return keys


def _err(e):
    return str(getattr(e, "reason", None) or e)[:120]


def _probe(url, post=False):
    """Hurtigt tjek af, om en testserver kan nås. Returnerer (ok, ms, fejltekst)."""
    t0 = time.time()
    try:
        req = urllib.request.Request(url, data=b"0" * 1000 if post else None, method="POST" if post else "GET", headers=SPEED_HEADERS)
        with urllib.request.urlopen(req, timeout=5) as r:
            r.read(2048)
        return True, int((time.time() - t0) * 1000), None
    except Exception as e:
        return False, None, _err(e)


def speed_check():
    out = []
    for k in speed_order():
        s = SPEED_SERVERS[k]
        ok, ms, err = _probe(s["down"])
        row = {"key": k, "name": s["name"], "down_ok": ok, "ms": ms, "err": err, "up": s["up"] is not None, "up_ok": None}
        if s["up"]:
            row["up_ok"] = _probe(s["up"], True)[0]
        out.append(row)
    return out


def speed_down_info(seconds=6, threads=4):
    if DEMO:
        return {"mbit": demo_speed("down"), "server": "Demo", "errors": []}
    errs = []
    for k in speed_order():
        s = SPEED_SERVERS[k]
        ok, _, err = _probe(s["down"])
        if not ok:
            errs.append(f'{s["name"]}: {err}')
            continue
        v = _download(seconds, threads, s["down"])
        if v is not None:
            return {"mbit": v, "server": s["name"], "errors": errs}
        errs.append(f'{s["name"]}: ingen data modtaget')
    return {"mbit": None, "server": None, "errors": errs}


def _upload(seconds, threads, url):
    payload = b"0" * 1_500_000
    deadline = time.time() + seconds
    lock = threading.Lock()
    tot = {"b": 0}
    t0 = time.time()

    def worker():
        while time.time() < deadline:
            try:
                req = urllib.request.Request(url, data=payload, method="POST", headers=SPEED_HEADERS)
                with urllib.request.urlopen(req, timeout=10) as r:
                    r.read()
                with lock:
                    tot["b"] += len(payload)
            except Exception:
                time.sleep(0.2)

    ts = [threading.Thread(target=worker, daemon=True) for _ in range(threads)]
    [t.start() for t in ts]
    [t.join(seconds + 12) for t in ts]
    el = time.time() - t0
    return round(tot["b"] * 8 / 1e6 / el, 1) if tot["b"] else None


def speed_up_info(seconds=5, threads=3):
    if DEMO:
        return {"mbit": demo_speed("up"), "server": "Demo", "errors": []}
    errs = []
    for k in speed_order():
        s = SPEED_SERVERS[k]
        if not s["up"]:
            continue
        ok, _, err = _probe(s["up"], True)
        if not ok:
            errs.append(f'{s["name"]}: {err}')
            continue
        v = _upload(seconds, threads, s["up"])
        if v is not None:
            return {"mbit": v, "server": s["name"], "errors": errs}
        errs.append(f'{s["name"]}: ingen data sendt')
    if not errs:
        errs.append("Ingen af testserverne understøtter upload")
    return {"mbit": None, "server": None, "errors": errs}


def speed_down(seconds=6, threads=4):
    return speed_down_info(seconds, threads)["mbit"]


def speed_up(seconds=5, threads=3):
    return speed_up_info(seconds, threads)["mbit"]


# --------------------------------------------------------- enhedsscan (LAN)
def parse_arp(text):
    out = {}
    for line in text.splitlines():
        m = re.search(r"\((\d+\.\d+\.\d+\.\d+)\) at ([0-9a-f:]{1,17})", line, re.I)
        if not m:
            m = re.match(r"\s*(\d+\.\d+\.\d+\.\d+)\s+([0-9a-f]{2}(?:-[0-9a-f]{2}){5})\s+\w+", line, re.I)
        if not m:
            m = re.match(r"(\d+\.\d+\.\d+\.\d+) dev \S+ lladdr ([0-9a-f:]{17})\s+(?!FAILED)", line, re.I)
        if not m:
            continue
        ip, mac = m.group(1), norm_mac(m.group(2))
        if not mac or mac in ("ff:ff:ff:ff:ff:ff", "00:00:00:00:00:00") or mac.startswith("01:00:5e"):
            continue
        if ip.endswith(".255") or int(ip.split(".")[0]) >= 224:
            continue
        out[ip] = mac
    return out


def read_arp():
    if SYSTEM == "Linux":
        t = run(["ip", "neigh"], 6) or run(["arp", "-an"], 6)
    else:
        t = run(["arp", "-a"], 8)
    return parse_arp(t)


_oui = {"loaded": False, "map": {}}


def load_oui():
    if _oui["loaded"]:
        return _oui["map"]
    _oui["loaded"] = True
    path = os.path.join(DATA_DIR, "oui.csv")
    if not os.path.exists(path):
        try:
            req = urllib.request.Request("https://standards-oui.ieee.org/oui/oui.csv",
                                         headers={"User-Agent": "wifi-diagnose"})
            with urllib.request.urlopen(req, timeout=10) as r:
                os.makedirs(DATA_DIR, exist_ok=True)
                with open(path, "wb") as f:
                    f.write(r.read())
        except Exception:
            return _oui["map"]
    try:
        with open(path, newline="", encoding="utf-8", errors="replace") as f:
            for row in csv.reader(f):
                if len(row) >= 3 and len(row[1]) == 6:
                    _oui["map"][row[1].upper()] = row[2]
    except Exception:
        pass
    return _oui["map"]


def is_private_mac(mac):
    return mac[1] in "26ae"


def vendor_of(mac):
    if is_private_mac(mac):
        return "Privat adresse"
    v = load_oui().get(mac.replace(":", "")[:6].upper())
    if not v:
        return None
    v = re.split(r",| Inc| Co\.| Ltd| GmbH| A/S| Corporation", v)[0].strip()
    return v or None


KIND_WORDS = [
    ("network", ("tp-link", "tp link", "netgear", "asus", "avm", "ubiquiti", "zyxel", "d-link", "linksys",
                 "eero", "sagemcom", "technicolor", "arris", "huawei", "mikrotik", "fritz", "cisco", "google")),
    ("tv", ("lg elec", "sony", "roku", "vizio", "tcl", "hisense", "samsung")),
    ("speaker", ("sonos", "bose", "harman")),
    ("light", ("philips", "signify", "ikea", "lifx", "nanoleaf")),
    ("printer", ("canon", "epson", "brother", "hewlett", "hp inc", "xerox", "lexmark")),
    ("iot", ("espressif", "tuya", "shelly", "xiaomi", "ajax", "hikvision", "dahua", "tado", "wiser", "schneider")),
    ("computer", ("intel", "dell", "lenovo", "microsoft", "liteon", "realtek", "azurewave")),
    ("phone", ("apple", "oneplus", "oppo", "vivo", "motorola")),
]


def guess_kind(vendor, mac):
    if not vendor or vendor == "Privat adresse":
        return "phone" if vendor else "unknown"
    low = vendor.lower()
    for kind, words in KIND_WORDS:
        if any(w in low for w in words):
            return kind
    return "unknown"


RISKY_PORTS = {21: ("ftp", "Åben port 21 (FTP) sender i klartekst.", "warn"),
               23: ("telnet", "Åben port 23 (Telnet) er usikker.", "warn"),
               3389: ("rdp", "Fjernskrivebord (port 3389) er åbent på netværket.", "info"),
               5900: ("vnc", "VNC-fjernstyring (port 5900) er åben på netværket.", "info")}


def check_ports(ip, timeout=0.35):
    flags = []
    for port, (fid, text, sev) in RISKY_PORTS.items():
        try:
            with socket.create_connection((ip, port), timeout=timeout):
                flags.append({"id": fid, "text": text, "severity": sev})
        except Exception:
            pass
    return flags


def scan_network():
    if DEMO:
        return demo_scan()
    local, gw = get_local_ip(), get_gateway()
    if not local:
        return {"error": "Ingen netværksforbindelse fundet.", "devices": []}
    base = ".".join(local.split(".")[:3])
    ips = [f"{base}.{i}" for i in range(1, 255) if f"{base}.{i}" != local]
    with ThreadPoolExecutor(64) as ex:
        list(ex.map(lambda ip: ping_once(ip, 0.8), ips))
    arp = {ip: mac for ip, mac in read_arp().items() if ip.startswith(base + ".")}

    def host(ip):
        try:
            return socket.gethostbyaddr(ip)[0]
        except Exception:
            return None

    with ThreadPoolExecutor(32) as ex:
        hf = {ip: ex.submit(host, ip) for ip in arp}
        pf = {ip: ex.submit(check_ports, ip) for ip in arp}
        wait(list(hf.values()) + list(pf.values()), timeout=6)
    devices = []
    for ip, mac in sorted(arp.items(), key=lambda kv: tuple(int(x) for x in kv[0].split("."))):
        vendor = vendor_of(mac)
        devices.append({
            "mac": mac, "ip": ip, "vendor": vendor, "kind": "router" if ip == gw else guess_kind(vendor, mac),
            "host": hf[ip].result() if hf[ip].done() else None,
            "flags": pf[ip].result() if pf[ip].done() else [],
            "is_gateway": ip == gw, "private_mac": is_private_mac(mac),
        })
    return {"devices": devices, "gateway": gw, "local_ip": local,
            "gateway_mac": arp.get(gw), "t": time.time()}


# ------------------------------------------------------------------- demo
_demo = {"base": -61.0, "t0": time.time()}
_rng = random.Random(7)


def demo_nudge(db):
    _demo["base"] = max(-90.0, min(-30.0, _demo["base"] + float(db)))
    return _demo["base"]


def demo_wifi():
    rssi = round(_demo["base"] + _rng.gauss(0, 1.4))
    return {"connected": True, "ssid": "Hjemmenet", "bssid": "aa:bb:cc:00:00:01", "rssi": rssi, "noise": -92,
            "band": "5", "channel": 36, "rate": round(max(20, 576 + (rssi + 60) * 14 + _rng.gauss(0, 20))),
            "phy": "802.11ax", "security": "WPA3 Personal", "system": "Demo", "t": time.time()}


def demo_nearby():
    return [{"ssid": "Naboen", "channel": 36, "band": "5", "rssi": -66, "bssid": "11:22:33:44:55:01"},
            {"ssid": "Kaffe-Wifi", "channel": 36, "band": "5", "rssi": -71, "bssid": "11:22:33:44:55:02"},
            {"ssid": "Villa_5G", "channel": 40, "band": "5", "rssi": -74, "bssid": "11:22:33:44:55:03"},
            {"ssid": "Hjemmenet", "channel": 6, "band": "2.4", "rssi": -50, "bssid": "aa:bb:cc:00:00:01"}]


def demo_ping(host):
    base = 2.5 if host.startswith("192.168") else 14.0
    loss = max(0, (-_demo["base"] - 70) * 0.01)
    if _rng.random() < loss:
        return None
    return round(max(0.8, base + (-_demo["base"] - 55) * 0.25 + abs(_rng.gauss(0, 1.5))), 1)


def demo_speed(kind):
    f = max(0.03, min(1.0, 1 - (-_demo["base"] - 48) / 40))
    return round((290 if kind == "down" else 48) * f * (0.93 + _rng.random() * 0.08), 1)


def demo_scan():
    rows = [("Router", "192.168.1.1", "Sagemcom", "router"), ("Hovedpunkt", "192.168.1.2", "Google", "network"),
            ("Mesh Kontor", "192.168.1.3", "Google", "network"), ("Smart-TV", "192.168.1.20", "Samsung", "tv"),
            ("iPhone", "192.168.1.21", "Privat adresse", "phone"), ("MacBook", "192.168.1.22", "Apple", "computer"),
            ("Sonos Stue", "192.168.1.23", "Sonos", "speaker"), ("Hue Bridge", "192.168.1.24", "Signify", "light"),
            ("Printer", "192.168.1.25", "Brother", "printer"), ("Kamera Indkørsel", "192.168.1.26", "Hikvision", "iot"),
            ("Ukendt enhed", "192.168.1.47", None, "unknown"), ("Tado bridge", "192.168.1.28", "Tado", "iot"),
            ("Shelly 1", "192.168.1.29", "Shelly", "iot"), ("Android-telefon", "192.168.1.30", "Privat adresse", "phone")]
    devs = []
    for i, (host, ip, vendor, kind) in enumerate(rows):
        flags = [{"id": "telnet", "text": RISKY_PORTS[23][1], "severity": "warn"}] if ip.endswith(".47") else []
        devs.append({"mac": f"aa:bb:cc:dd:00:{i + 1:02x}", "ip": ip, "vendor": vendor, "kind": kind, "host": host,
                     "flags": flags, "is_gateway": i == 0, "private_mac": vendor == "Privat adresse"})
    return {"devices": devs, "gateway": "192.168.1.1", "local_ip": "192.168.1.50",
            "gateway_mac": devs[0]["mac"], "t": time.time()}


# ------------------------------------------------- opmåling (kort/heatmap)
def survey_sample(fast=False, speed=False, x=None, y=None, aps=None):
    """Ét målepunkt på plantegningen: median-signal, tilgængelige punkter, svartid (og evt. hastighed)."""
    if DEMO:
        return demo_survey(x, y, aps or [], speed)
    n = 1 if fast else (2 if SYSTEM == "Darwin" else 3)
    ws = []
    for i in range(n):
        ws.append(get_wifi())
        if i < n - 1:
            time.sleep(0.35)
    ok = [w for w in ws if w.get("connected") and w.get("rssi") is not None]
    last = (ok or ws or [{}])[-1]
    out = {"t": time.time(), "connected": bool(ok), "rssi": None, "bssid": last.get("bssid"),
           "ssid": last.get("ssid"), "channel": last.get("channel"), "band": last.get("band"),
           "rate": last.get("rate")}
    if ok:
        vals = sorted(w["rssi"] for w in ok)
        out["rssi"] = vals[len(vals) // 2]
    nearby = []
    try:
        nearby = [{"bssid": n_.get("bssid"), "ssid": n_.get("ssid"), "rssi": n_.get("rssi"),
                   "channel": n_.get("channel")} for n_ in get_nearby() if n_.get("rssi") is not None][:30]
    except Exception:
        pass
    if out["bssid"] and out["rssi"] is not None and not any(n_["bssid"] == out["bssid"] for n_ in nearby):
        nearby.append({"bssid": out["bssid"], "ssid": out["ssid"], "rssi": out["rssi"], "channel": out["channel"]})
    out["nearby"] = nearby
    gw = get_gateway()
    out["lat_gw"] = ping_once(gw, 1.0) if gw else None
    if speed:
        out["down"] = speed_down(3, 4)
    return out


def _demo_rssi(ax, ay, x, y):
    """Enkel model: 16 x 9,6 m plan, to indervægge (x = 0,33 og 0,62) dæmper 7 dB hver."""
    dm = math.hypot((x - ax) * 16, (y - ay) * 9.6)
    walls = sum(1 for wx in (0.33, 0.62) if (ax - wx) * (x - wx) < 0)
    return -38 - 24 * math.log10(max(dm, 1)) - 7 * walls


def demo_survey(x, y, aps, speed=False, noise=True):
    aps = [a for a in aps if a.get("x") is not None]
    if x is None or not aps:
        w = demo_wifi()
        return {"t": time.time(), "connected": True, "rssi": w["rssi"], "bssid": w["bssid"], "ssid": w["ssid"],
                "channel": 36, "band": "5", "rate": w["rate"], "lat_gw": demo_ping("192.168.1.1"), "nearby": []}
    g = (lambda: _rng.gauss(0, 1.2)) if noise else (lambda: 0)
    sig = {a["bssid"]: _demo_rssi(a["x"], a["y"], x, y) + g() for a in aps}
    best = max(sig, key=sig.get)
    rssi = round(sig[best])
    ap = next(a for a in aps if a["bssid"] == best)
    main = next((a for a in aps if a.get("role") == "main"), None)
    f = max(0.04, min(1.0, 1 - (-rssi - 48) / 42))
    down, lat = 300 * f, 2 + (-rssi - 45) * 0.12
    if ap.get("role") == "mesh" and main:
        bh = _demo_rssi(main["x"], main["y"], ap["x"], ap["y"])
        down = min(down, 300 * max(0.03, min(1.0, 1 - (-bh - 45) / 45)))
        lat += max(0, -bh - 60) * 0.9
    out = {"t": time.time(), "connected": True, "rssi": rssi, "bssid": best, "ssid": "Hjemmenet", "channel": 36,
           "band": "5", "rate": round(max(20, 576 + (rssi + 60) * 14)), "lat_gw": round(lat, 1),
           "nearby": [{"bssid": b, "ssid": "Hjemmenet", "rssi": round(v), "channel": 36} for b, v in sig.items()]}
    if speed:
        out["down"] = round(down * (0.93 + _rng.random() * 0.08), 1)
    return out


def demo_plan_svg():
    walls = [(330, 20, 330, 250), (330, 330, 330, 580), (620, 20, 620, 150), (620, 230, 620, 580),
             (620, 300, 980, 300), (20, 300, 330, 300)]
    lines = "".join(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}"/>' for a, b, c, d in walls)
    labels = [("Entré", 40, 60), ("Stue", 350, 60), ("Køkken", 350, 360), ("Kontor", 640, 60),
              ("Bryggers", 640, 340), ("Spisestue", 40, 340)]
    texts = "".join(f'<text x="{x}" y="{y}">{t}</text>' for t, x, y in labels)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="600" viewBox="0 0 1000 600">'
            '<rect width="1000" height="600" fill="#fbfaf6"/>'
            f'<g stroke="#2a3342" stroke-width="6" stroke-linecap="round" fill="none"><rect x="20" y="20" width="960" height="560"/>{lines}</g>'
            f'<g font-family="Arial,Helvetica,sans-serif" font-size="22" fill="#47546a">{texts}</g></svg>')
