#!/usr/bin/env python3
"""Wi-Fi-diagnose: lokal webapp der finder årsagen til dårligt Wi-Fi i boligen.

Start:   python3 wifi_diagnose.py        (Mac)     /   py wifi_diagnose.py   (Windows)
Demo:    python3 wifi_diagnose.py --demo (eksempeldata, intet måles)

Serveren lytter kun på 127.0.0.1. Den læser og måler, men ændrer aldrig indstillinger.
"""
import argparse
import base64
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import uuid
import urllib.request
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

import diagnose
import probes
import projects
import unifi
import version

ASSETS = ("/assets/icon.svg", "/assets/icon-192.png", "/assets/icon-512.png", "/assets/icon.ico", "/assets/inter.woff2")
# lokal tekstgenkendelse (læser rumnavne på plantegningen i browseren)
THREE_ASSETS = ("three.module.min.js", "RoundedBoxGeometry.js", "RoomEnvironment.js", "furniture3d.js", "house3d.js")   # 3D-visningen (Three.js), indlæses først når 3D åbnes
OCR_ASSETS = ("tesseract.min.js", "worker.min.js", "tesseract-core-simd-lstm.wasm.js", "dan.traineddata.gz")
ASSET_TYPES = {"svg": "image/svg+xml", "png": "image/png", "ico": "image/x-icon", "woff2": "font/woff2", "js": "text/javascript", "gz": "application/octet-stream"}
HERE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))   # i en exe ligger dashboard.html i den udpakkede mappe
GOOD_HOSTS = ("127.0.0.1", "localhost")
PLAN_RE = re.compile(r"[A-Za-z0-9_-]{1,60}\.(jpg|png|svg|webp)")


def empty_state():
    return {"version": 1, "settings": {"down": None, "up": None}, "floors": [], "rooms": [], "aps": [],
            "devices": [], "measurements": [], "nearby": [], "net": {}, "plans": {}, "surveys": [], "log": []}


def demo_state():
    s = empty_state()
    s["settings"] = {"down": 300, "up": 50}
    s["floors"] = [{"id": "f3", "name": "1. sal"}, {"id": "f2", "name": "Grundplan"}, {"id": "f1", "name": "Kælder"}]
    rooms = [("r1", "f3", "Soveværelse", 0, 0, 4, 2), ("r2", "f3", "Garderobe", 4, 0, 4, 2),
             ("r3", "f3", "Repo", 8, 0, 4, 2), ("r4", "f2", "Stue", 0, 0, 4, 2), ("r5", "f2", "Køkken", 4, 0, 4, 2),
             ("r6", "f2", "Kontor", 8, 0, 4, 2), ("r7", "f2", "Spisestue", 0, 2, 4, 2),
             ("r8", "f1", "Under trappen", 0, 0, 5, 2)]
    s["rooms"] = [dict(id=i, floor=f, name=n, x=x, y=y, w=w, h=h) for i, f, n, x, y, w, h in rooms]
    s["aps"] = [dict(id="a1", name="Hovedpunkt", role="main", room="r8", bssid="aa:bb:cc:00:00:01"),
                dict(id="a2", name="Mesh Kontor", role="mesh", room="r6", bssid="aa:bb:cc:00:00:02")]
    now = time.time()
    data = [("r8", 288, 44, -38, 2, 0), ("r4", 246, 41, -52, 6, 0), ("r5", 211, 36, -57, 9, 0),
            ("r6", 9, 8, -49, 14, 0), ("r1", 54, 12, -71, 31, 3), ("r2", 290, 46, -50, 5, 0)]
    for i, (rid, d, u, rssi, lat, loss) in enumerate(data):
        s["measurements"].append(dict(id=f"m{i}", room=rid, t=now - 3600 + i * 120, tag="", rssi=rssi, band="5",
                                      channel=36, ssid="Hjemmenet", bssid="aa:bb:cc:00:00:01", rate=400, down=d,
                                      up=u, lat_gw=lat / 3, lat_net=lat + 8, jitter=1.5, loss=loss))
    s["aps"] = [dict(id="a1", name="Hovedpunkt", role="main", room="r7", bssid="aa:bb:cc:00:00:01",
                     plan=dict(floor="f2", x=0.15, y=0.72)),
                dict(id="a2", name="Mesh Kontor", role="mesh", room="r6", bssid="aa:bb:cc:00:00:02",
                     plan=dict(floor="f2", x=0.36, y=0.42))]
    os.makedirs(os.path.join(probes.DATA_DIR, "plans"), exist_ok=True)
    with open(os.path.join(probes.DATA_DIR, "plans", "demo_f2.svg"), "w", encoding="utf-8") as f:
        f.write(probes.demo_plan_svg())
    ws = [("beton", .02, .033, .98, .033), ("beton", .98, .033, .98, .967), ("beton", .98, .967, .02, .967), ("beton", .02, .967, .02, .033),
          ("mursten", .33, .033, .33, .417), ("mursten", .33, .55, .33, .967),
          ("mursten", .62, .033, .62, .25), ("mursten", .62, .383, .62, .967),
          ("gips", .62, .5, .98, .5), ("gips", .02, .5, .33, .5)]
    s["plans"] = {"f2": dict(file="demo_f2.svg", w=1000, h=600, m_per_w=16,
                             walls=[dict(id="w%d" % i, mat=m, x1=a1, y1=b1, x2=a2, y2=b2) for i, (m, a1, b1, a2, b2) in enumerate(ws)],
                             bounds=dict(pts=[[.02, .033], [.98, .033], [.98, .967], [.02, .967]]))}

    def make_survey(sid, name, tag, t, mx, my):
        aps = [dict(id="a1", name="Hovedpunkt", role="main", bssid="aa:bb:cc:00:00:01", x=0.15, y=0.72),
               dict(id="a2", name="Mesh Kontor", role="mesh", bssid="aa:bb:cc:00:00:02", x=mx, y=my)]
        pts = []
        for yi in range(5):
            for xi in range(7):
                x, y = 0.07 + xi * 0.143, 0.12 + yi * 0.19
                smp = probes.demo_survey(x, y, aps, speed=True)
                pts.append(dict(id=f"{sid}p{yi}{xi}", x=round(x, 3), y=round(y, 3), t=t + len(pts), rssi=smp["rssi"],
                                bssid=smp["bssid"], ssid=smp["ssid"], channel=36, band="5", rate=smp["rate"],
                                lat_gw=smp["lat_gw"], down=smp["down"], nearby=smp["nearby"]))
        return dict(id=sid, name=name, tag=tag, t=t, floor="f2", points=pts, aps=aps)

    s["surveys"] = [make_survey("sv1", "Før flytning", "før", now - 7200, 0.88, 0.25),
                    make_survey("sv2", "Efter flytning", "efter", now - 600, 0.36, 0.42)]
    s["log"] = [dict(t=now - 3000, text="Mesh Kontor flyttet på Grundplan: fra kontorets hjørne til midt i huset, tættere på hovedpunktet.")]
    s["nearby"] = probes.demo_nearby()
    r = probes.demo_scan()
    for d in r["devices"]:
        s["devices"].append(dict(d, name=d.get("host") or "", room=None, online=True, lastSeen=now))
    s["net"] = {"gateway": r["gateway"], "local_ip": r["local_ip"], "lastScan": now}
    return s


def make_demo():
    """To eksempel-projekter, så projektvælgeren kan prøves af."""
    other = empty_state()
    other["settings"] = {"down": 500, "up": 100}
    other["floors"] = [{"id": "g1", "name": "Grundplan"}]
    return [(demo_state(), "Hansen - Eksempelvej 1", "Familien Hansen", "Eksempelvej 1, 8000 Aarhus C"),
            (other, "Nordlys ApS - Havnegade 12", "Nordlys ApS", "Havnegade 12, 7100 Vejle")]


def apply_settings(st):
    probes.SPEED_PREF = (st.get("settings") or {}).get("speed_server") or "auto"


def load_state(pid=None):
    projects.ensure(empty_state, make_demo)
    st = projects.load(pid)
    apply_settings(st)
    return st


def save_state(state, pid=None):
    apply_settings(state)
    return projects.save(state, pid)


def live_sample():
    gw = probes.get_gateway()
    with ThreadPoolExecutor(3) as ex:
        w = ex.submit(probes.get_wifi)
        g = ex.submit(probes.ping_once, gw, 1.0) if gw else None
        n = ex.submit(probes.net_latency)
        return {"t": time.time(), "wifi": w.result(), "gateway": gw,
                "lat_gw": g.result() if g else None, "lat_net": n.result()}


_LATEST = {"t": 0, "v": None}


def latest_release():
    """Nyeste udgivelse på GitHub (kun hvis repoet er offentligt; et privat repo giver bare None). Huskes en time."""
    if probes.DEMO or not version.REPO or time.time() - _LATEST["t"] < 3600:
        return _LATEST["v"]
    _LATEST["t"] = time.time()
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{version.REPO}/releases/latest", headers={"Accept": "application/vnd.github+json", "User-Agent": "WifiSurvey"})
        with urllib.request.urlopen(req, timeout=4) as r:
            d = json.loads(r.read().decode("utf-8"))
        _LATEST["v"] = {"tag": d.get("tag_name"), "url": d.get("html_url")}
    except Exception:
        _LATEST["v"] = None
    return _LATEST["v"]


def _parse_changelog(name, limit):
    """Afsnit fra en ændringslog som [{"v": "1.2.3", "items": [...]}]. Ligger i exe'en og ved siden af koden."""
    for d in (HERE, os.path.dirname(os.path.abspath(__file__))):
        f = os.path.join(d, name)
        if os.path.exists(f):
            break
    else:
        return []
    out, cur = [], None
    with open(f, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r"^##\s+\[?([0-9][^\]\s]*)", line)
            if m:
                if len(out) >= limit:
                    break
                cur = {"v": m.group(1), "items": []}
                out.append(cur)
            elif cur is not None and line.startswith("- "):
                cur["items"].append(line[2:].strip())
            elif cur is not None and cur["items"] and line.startswith("  ") and line.strip():
                cur["items"][-1] += " " + line.strip()
    return out


def read_changelog(limit=15, lang="en"):
    """De nyeste versioner. På dansk bruges CHANGELOG.da.md, og versioner der mangler der, får den engelske tekst (markeret en=True)."""
    en = _parse_changelog("CHANGELOG.md", limit)
    if lang != "da":
        return en
    da = {v["v"]: v["items"] for v in _parse_changelog("CHANGELOG.da.md", limit + 5) if v["items"]}
    return [{"v": v["v"], "items": da[v["v"]]} if v["v"] in da else dict(v, en=True) for v in en]


class Handler(BaseHTTPRequestHandler):
    server_version = "WifiDiagnose"

    def log_message(self, *a):
        pass

    # --- sikkerhed: kun lokale kald (beskytter mod DNS-rebinding og fremmede sider)
    def _allowed(self):
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        origin = self.headers.get("Origin")
        if host not in GOOD_HOSTS:
            return False
        return not origin or urlparse(origin).hostname in GOOD_HOSTS

    def _send(self, obj, code=200, ctype="application/json; charset=utf-8", extra=None):
        body = obj if isinstance(obj, bytes) else json.dumps(obj, ensure_ascii=False).encode("utf-8")
        try:
            self._send_raw(body, code, ctype, extra)
        except (ConnectionError, OSError):
            pass  # browseren lukkede forbindelsen (fx afbrudt live-kald) - ufarligt

    def _send_raw(self, body, code, ctype, extra):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _body(self, limit=5_000_000):
        n = int(self.headers.get("Content-Length") or 0)
        if n > limit:
            return {}
        try:
            return json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            return {}

    def do_GET(self):
        if not self._allowed():
            return self._send({"error": "forbudt"}, 403)
        u = urlparse(self.path)
        q = parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                with open(os.path.join(HERE, "dashboard.html"), "rb") as f:
                    return self._send(f.read(), 200, "text/html; charset=utf-8")
            if u.path.startswith("/api/plan/"):
                name = u.path.rsplit("/", 1)[-1]
                if not PLAN_RE.fullmatch(name):
                    return self._send({"error": "ugyldigt navn"}, 400)
                path = os.path.join(probes.DATA_DIR, "plans", name)
                if not os.path.exists(path):
                    return self._send({"error": "findes ikke"}, 404)
                ctype = {"jpg": "image/jpeg", "png": "image/png", "svg": "image/svg+xml", "webp": "image/webp"}[name.rsplit(".", 1)[-1]]
                with open(path, "rb") as f:
                    return self._send(f.read(), 200, ctype,
                                      {"Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; sandbox"})
            if u.path.startswith("/assets/three/") and u.path[14:] in THREE_ASSETS:
                try:
                    with open(os.path.join(HERE, "assets", "three", u.path[14:]), "rb") as f:
                        return self._send(f.read(), 200, "text/javascript; charset=utf-8", {"Cache-Control": "max-age=3600"})
                except OSError:
                    return self._send({"error": "3D-filerne mangler"}, 404)
            if u.path.startswith("/assets/ocr/") and u.path[12:] in OCR_ASSETS:
                try:
                    with open(os.path.join(HERE, "assets", "ocr", u.path[12:]), "rb") as f:
                        return self._send(f.read(), 200, ASSET_TYPES[u.path.rsplit(".", 1)[-1]], {"Cache-Control": "max-age=86400"})
                except OSError:
                    return self._send({"error": "OCR-filerne mangler"}, 404)
            if u.path == "/favicon.ico" or u.path in ASSETS:
                name = "icon.ico" if u.path == "/favicon.ico" else u.path.rsplit("/", 1)[-1]
                try:
                    with open(os.path.join(HERE, "assets", name), "rb") as f:
                        return self._send(f.read(), 200, ASSET_TYPES[name.rsplit(".", 1)[-1]], {"Cache-Control": "max-age=86400"})
                except OSError:
                    return self._send(b"", 204, "image/x-icon")
            if u.path == "/manifest.webmanifest":
                return self._send(json.dumps({"name": "Wi-Fi Survey", "short_name": "Wi-Fi Survey", "start_url": "/", "display": "standalone",
                                              "background_color": "#0b2240", "theme_color": "#0b2240",
                                              "icons": [{"src": "/assets/icon.svg", "sizes": "any", "type": "image/svg+xml"},
                                                        {"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png"},
                                                        {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png"}]}).encode(),
                                  200, "application/manifest+json")
            if u.path == "/api/changelog":
                return self._send({"versions": read_changelog(lang=(q.get("lang") or ["en"])[0])})
            if u.path == "/api/version":
                return self._send({"version": version.VERSION, "repo": version.REPO, "frozen": bool(getattr(sys, "frozen", False)),
                                   "data_dir": probes.DATA_DIR, "latest": None if q.get("check") == ["0"] else latest_release()})
            if u.path == "/api/brand":
                return self._send({"brand": load_brand()})
            if u.path == "/api/state":
                return self._send({"state": load_state(), "meta": {"demo": probes.DEMO, "system": probes.SYSTEM}})
            if u.path == "/api/projects":
                projects.ensure(empty_state, make_demo)
                return self._send({"projects": projects.listing(), "active": projects.active()})
            if u.path == "/api/project/export":
                pid = (q.get("id") or [""])[0]
                if not projects.exists(pid):
                    return self._send({"error": "projektet findes ikke"}, 404)
                return self._send(projects.export(pid))
            if u.path == "/api/speed/check":
                return self._send({"servers": probes.speed_check(), "pref": probes.SPEED_PREF})
            if u.path == "/api/live":
                return self._send(live_sample())
            if u.path == "/api/wifi":
                return self._send(probes.get_wifi())
            if u.path == "/api/nearby":
                nb = probes.get_nearby(scan=True)
                return self._send({"nearby": nb, "reason": probes.NEARBY_REASON["r"]})
            if u.path == "/api/ping":
                n = max(3, min(20, int((q.get("n") or ["8"])[0])))
                gw = probes.get_gateway()
                with ThreadPoolExecutor(2) as ex:
                    g = ex.submit(probes.ping_series, gw, n) if gw else None
                    i = ex.submit(probes.internet_series, n)
                    return self._send({"gateway": g.result() if g else None, "internet": i.result(), "ip": gw})
            if u.path == "/api/diagnose":
                return self._send(diagnose.diagnose(load_state(), "en" if (parse_qs(u.query).get("lang") or [""])[0] == "en" else "da"))
            return self._send({"error": "ukendt"}, 404)
        except Exception as e:
            return self._send({"error": str(e)}, 500)

    def do_POST(self):
        if not self._allowed():
            return self._send({"error": "forbudt"}, 403)
        u = urlparse(self.path)
        body = self._body({"/api/plan": 15_000_000, "/api/project/import": 80_000_000}.get(u.path, 5_000_000))
        try:
            if u.path == "/api/state":
                st = body.get("state")
                if not isinstance(st, dict):
                    return self._send({"error": "ugyldig tilstand"}, 400)
                pid = save_state(st, body.get("pid"))
                if not pid:
                    return self._send({"error": "projektet findes ikke"}, 404)
                return self._send({"ok": True, "pid": pid})
            if u.path == "/api/brand":
                return self._send({"ok": True, "brand": save_brand(body.get("brand"))})
            if u.path == "/api/project/new":
                pid = projects.create(empty_state(), body.get("name") or body.get("address") or body.get("customer"),
                                      body.get("customer"), body.get("address"), body.get("note"))
                projects.set_active(pid)
                return self._send({"ok": True, "id": pid})
            if u.path == "/api/project/open":
                projects.set_active(str(body.get("id", "")))
                return self._send({"ok": True})
            if u.path == "/api/project/update":
                projects.update_meta(str(body.get("id", "")), body.get("name"), body.get("customer"), body.get("address"), body.get("note"))
                return self._send({"ok": True})
            if u.path == "/api/project/duplicate":
                return self._send({"ok": True, "id": projects.duplicate(str(body.get("id", "")), body.get("name"))})
            if u.path == "/api/project/delete":
                projects.delete(str(body.get("id", "")))
                projects.ensure(empty_state, make_demo)
                return self._send({"ok": True, "active": projects.active()})
            if u.path == "/api/project/import":
                if not body:
                    return self._send({"error": "filen er tom eller for stor (maks. 80 MB)"}, 400)
                pid = projects.import_(body)
                projects.set_active(pid)
                return self._send({"ok": True, "id": pid})
            if u.path == "/api/plan":
                m = re.fullmatch(r"data:image/(jpeg|png|svg\+xml|webp);base64,([A-Za-z0-9+/=\s]+)", str(body.get("data", "")))
                if not m:
                    return self._send({"error": "ugyldigt billede"}, 400)
                ext = {"jpeg": "jpg", "png": "png", "svg+xml": "svg", "webp": "webp"}[m.group(1)]
                pid = re.sub(r"[^A-Za-z0-9_-]", "", str(body.get("id", "plan")))[:50] or "plan"
                name = f"{pid}.{ext}"
                os.makedirs(os.path.join(probes.DATA_DIR, "plans"), exist_ok=True)
                with open(os.path.join(probes.DATA_DIR, "plans", name), "wb") as f:
                    f.write(base64.b64decode(m.group(2)))
                return self._send({"ok": True, "file": name})
            if u.path == "/api/unifi":
                try:
                    return self._send(unifi.fetch(str(body.get("url", "")), str(body.get("key", "")), body.get("site") or None,
                                                  body.get("insecure", True) is not False))
                except unifi.UnifiError as e:
                    return self._send({"error": str(e)}, 400)
            if u.path == "/api/survey_point":
                def fl(v):
                    return float(v) if isinstance(v, (int, float)) else None
                aps = [{"id": a.get("id"), "name": a.get("name"), "role": a.get("role"), "bssid": a.get("bssid"),
                        "x": fl(a.get("x")), "y": fl(a.get("y"))} for a in (body.get("aps") or [])[:10] if isinstance(a, dict)]
                return self._send(probes.survey_sample(bool(body.get("fast")), bool(body.get("speed")),
                                                       fl(body.get("x")), fl(body.get("y")), aps))
            if u.path == "/api/speed/down":
                return self._send(probes.speed_down_info())
            if u.path == "/api/speed/up":
                return self._send(probes.speed_up_info())
            if u.path == "/api/scan":
                return self._send(probes.scan_network())
            if u.path == "/api/ping_device":
                ip = str(body.get("ip", ""))
                if not ip.replace(".", "").isdigit():
                    return self._send({"error": "ugyldig ip"}, 400)
                return self._send(probes.ping_series(ip, 5))
            if u.path == "/api/demo/nudge" and probes.DEMO:
                return self._send({"base": probes.demo_nudge(body.get("db", 0))})
            if u.path == "/api/reset":
                save_state(empty_state(), body.get("pid"))
                return self._send({"ok": True})
            return self._send({"error": "ukendt"}, 404)
        except Exception as e:
            return self._send({"error": str(e)}, 500)


def free_port(start):
    for p in range(start, start + 20):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    return start


def app_browsers():
    """Edge/Chrome der kan åbne programmet i sit eget vindue (--app): uden faner og adresselinje, så tegningen får mere plads."""
    if sys.platform.startswith("win"):
        c = []
        for base in (os.environ.get("PROGRAMFILES(X86)"), os.environ.get("PROGRAMFILES"), os.environ.get("LOCALAPPDATA")):
            if base:
                c += [os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
                      os.path.join(base, "Google", "Chrome", "Application", "chrome.exe")]
        c = [x for x in c if os.path.isfile(x)]
        return sorted(c, key=lambda x: 0 if x.lower().endswith("chrome.exe") else 1)   # Chrome først, hvis den er installeret; ellers Edge, som altid findes
    if sys.platform == "darwin":
        c = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
        return [x for x in c if os.path.isfile(x)]
    return [w for w in (shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge")) if w]


def work_area():
    """Skærmens arbejdsområde (uden proceslinjen) på Windows, så app-vinduet kan åbne i fuld størrelse."""
    if not sys.platform.startswith("win"):
        return None
    try:
        import ctypes
        from ctypes import wintypes
        r = wintypes.RECT()
        if ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0):  # SPI_GETWORKAREA
            return (r.left, r.top, r.right, r.bottom)
    except Exception:
        pass
    return None


def open_ui(url, app=True):
    """Åbner brugerfladen som app-vindue, hvis Edge eller Chrome findes. Ellers i den almindelige browser."""
    if app:
        flags = {}
        if sys.platform.startswith("win"):
            flags["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        size = []
        wa = work_area()
        if wa:
            size = ["--window-position=%d,%d" % (wa[0], wa[1]), "--window-size=%d,%d" % (wa[2] - wa[0], wa[3] - wa[1])]
        app_url = url + ("&" if "?" in url else "?") + "app=1"
        for exe in app_browsers():
            try:
                subprocess.Popen([exe, "--app=" + app_url, "--start-maximized"] + size, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, **flags)
                return "app"
            except OSError:
                continue
    webbrowser.open(url)
    return "tab"


BRAND_KEYS = {"logo": 3_000_000, "color": 20, "name": 120, "contact": 200, "address": 200}


def brand_path():
    return os.path.join(probes.DATA_DIR, "brand.json")


def load_brand():
    """Logo, farve og firmaoplysninger til rapporten. Fælles for alle projekter på computeren."""
    try:
        with open(brand_path(), encoding="utf-8") as f:
            b = json.load(f)
        return b if isinstance(b, dict) else {}
    except (OSError, ValueError):
        return {}


def save_brand(b):
    b = b if isinstance(b, dict) else {}
    clean = {}
    for k, n in BRAND_KEYS.items():
        v = b.get(k)
        if isinstance(v, str) and v.strip() and len(v) <= n:
            clean[k] = v.strip()
    if "logo" in clean and not clean["logo"].startswith("data:image/"):
        clean.pop("logo")
    if "color" in clean and not re.fullmatch(r"#[0-9a-fA-F]{6}", clean["color"]):
        clean.pop("color")
    clean["footer"] = bool(b.get("footer", True))
    os.makedirs(probes.DATA_DIR, exist_ok=True)
    tmp = brand_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(clean, f)
    os.replace(tmp, brand_path())
    return clean


def main():
    ap = argparse.ArgumentParser(description="Wi-Fi-diagnose")
    ap.add_argument("--demo", action="store_true", help="vis eksempeldata, mål ikke noget")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--browser-tab", action="store_true", help="åbn i en almindelig browserfane i stedet for et app-vindue")
    a = ap.parse_args()
    if a.demo:
        probes.DEMO = True
    projects.ensure(empty_state, make_demo)
    port = free_port(a.port)
    class Quiet(ThreadingHTTPServer):
        daemon_threads = True

        def handle_error(self, request, client_address):
            if isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
                return
            super().handle_error(request, client_address)

    srv = Quiet(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"Wi-Fi Survey {version.VERSION} kører på {url}")
    print("Luk dette vindue (eller tryk Ctrl+C) for at stoppe programmet.", flush=True)
    if getattr(sys, "frozen", False):
        print(f"Data gemmes i {probes.DATA_DIR}", flush=True)
    if probes.DEMO:
        print("Demo-tilstand: alle tal er eksempler.")
    if not a.no_browser:
        threading.Timer(0.6, lambda: open_ui(url, app=not a.browser_tab)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nStoppet.")


if __name__ == "__main__":
    main()
