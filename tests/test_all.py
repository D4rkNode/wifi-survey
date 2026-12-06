import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import diagnose  # noqa: E402
import probes
import projects  # noqa: E402
import wifi_diagnose  # noqa: E402
import unifi  # noqa: E402
import json  # noqa: E402
import threading  # noqa: E402
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer  # noqa: E402

NETSH_EN = """
    Name                   : Wi-Fi
    State                  : connected
    SSID                   : Hjemmenet
    BSSID                  : aa:bb:cc:00:00:02
    Network type           : Infrastructure
    Radio type             : 802.11ax
    Authentication         : WPA3-Personal
    Channel                : 36
    Receive rate (Mbps)    : 576.5
    Transmit rate (Mbps)   : 480
    Signal                 : 82%
"""

NETSH_DA = """
    Navn                   : Wi-Fi
    Tilstand               : forbundet
    SSID                   : Hjemmenet
    AP BSSID               : AA-BB-CC-00-00-02
    Radiotype              : 802.11ac
    Godkendelse            : WPA2-Personlig
    Kanal                  : 6
    Modtagehastighed (Mbps): 144,4
    Overførselshastighed (Mbps): 130
    Signal                 : 70%
"""

NETSH_NETS = """
SSID 1 : Naboen
    Network type            : Infrastructure
    BSSID 1                 : 11:22:33:44:55:01
         Signal             : 66%
         Radio type         : 802.11n
         Channel            : 6
SSID 2 : Kaffe
    BSSID 1                 : 11:22:33:44:55:02
         Signal             : 40%
         Channel            : 36
"""

PROFILER = """
Wi-Fi:
      Software Versions:
          CoreWLAN: 16.0
      Interfaces:
        en0:
          Card Type: Wi-Fi
          Status: Connected
          Current Network Information:
            Hjemmenet:
              PHY Mode: 802.11ax
              Channel: 36 (5GHz, 80MHz)
              Security: WPA3 Personal
              Signal / Noise: -59 dBm / -91 dBm
              Transmit Rate: 576
          Other Local Wi-Fi Networks:
            Naboen:
              PHY Mode: 802.11n
              Channel: 1 (2GHz, 20MHz)
              Security: WPA2 Personal
              Signal / Noise: -70 dBm / -92 dBm
"""

AIRPORT = """
     agrCtlRSSI: -59
     agrCtlNoise: -91
          state: running
    lastTxRate: 576
           BSSID: aa:bb:cc:0:0:2
            SSID: Hjemmenet
         channel: 36,80
"""

IW = """Connected to aa:bb:cc:00:00:01 (on wlan0)
\tSSID: Hjemmenet
\tfreq: 5180
\tsignal: -57 dBm
\ttx bitrate: 433.3 MBit/s
"""


class Parsers(unittest.TestCase):
    def test_wifi_reason(self):
        loc = "Network shell commands need location permission to access WLAN information. Turn on Location services on the Location page in Privacy & security settings."
        self.assertEqual(probes.wifi_reason(loc, probes.parse_netsh_interfaces(loc)), "location")
        self.assertEqual(probes.wifi_reason("There is no wireless interface on the system.", {}), "noadapter")
        self.assertEqual(probes.wifi_reason("Der er ingen trådløs grænseflade på systemet.", {}), "noadapter")
        self.assertEqual(probes.wifi_reason("    State                  : disconnected", {"connected": False}), "off")
        self.assertIsNone(probes.wifi_reason(NETSH_EN, probes.parse_netsh_interfaces(NETSH_EN)))

    def test_netsh_en(self):
        d = probes.parse_netsh_interfaces(NETSH_EN)
        self.assertEqual(d["ssid"], "Hjemmenet")
        self.assertEqual(d["bssid"], "aa:bb:cc:00:00:02")
        self.assertEqual(d["rssi"], -59)
        self.assertEqual(d["channel"], 36)
        self.assertEqual(d["band"], "5")
        self.assertEqual(d["rate"], 576.5)
        self.assertTrue(d["connected"])

    def test_netsh_da(self):
        d = probes.parse_netsh_interfaces(NETSH_DA)
        self.assertEqual(d["rssi"], -65)
        self.assertEqual(d["channel"], 6)
        self.assertEqual(d["band"], "2.4")
        self.assertEqual(d["rate"], 144.4)
        self.assertEqual(d["bssid"], "aa:bb:cc:00:00:02")
        self.assertTrue(d["connected"])

    def test_netsh_networks(self):
        n = probes.parse_netsh_networks(NETSH_NETS)
        self.assertEqual(len(n), 2)
        self.assertEqual(n[0]["rssi"], -67)
        self.assertEqual(n[1]["channel"], 36)

    def test_profiler(self):
        cur, near = probes.parse_system_profiler_airport(PROFILER)
        self.assertEqual(cur["ssid"], "Hjemmenet")
        self.assertEqual(cur["rssi"], -59)
        self.assertEqual(cur["channel"], 36)
        self.assertEqual(cur["band"], "5")
        self.assertEqual(cur["rate"], 576)
        self.assertEqual(len(near), 1)
        self.assertEqual(near[0]["band"], "2.4")

    def test_airport(self):
        d = probes.parse_airport_I(AIRPORT)
        self.assertEqual(d["rssi"], -59)
        self.assertEqual(d["bssid"], "aa:bb:cc:00:00:02")
        self.assertEqual(d["channel"], 36)

    def test_iw(self):
        d = probes.parse_iw_link(IW)
        self.assertEqual(d["rssi"], -57)
        self.assertEqual(d["band"], "5")
        self.assertEqual(d["channel"], 36)

    def test_ping(self):
        self.assertEqual(probes.parse_ping("64 bytes from 1.1.1.1: icmp_seq=0 ttl=57 time=12.345 ms"), 12.345)
        self.assertEqual(probes.parse_ping("Svar fra 192.168.1.1: bytes=32 tid=2ms TTL=64"), 2.0)
        self.assertEqual(probes.parse_ping("Svar fra 192.168.1.1: bytes=32 tid<1ms TTL=64"), 1.0)
        self.assertIsNone(probes.parse_ping("Request timed out."))

    def test_arp(self):
        mac = "? (192.168.1.1) at 0:1a:2b:3c:4d:5e on en0 ifscope [ethernet]\n? (192.168.1.255) at ff:ff:ff:ff:ff:ff on en0"
        self.assertEqual(probes.parse_arp(mac), {"192.168.1.1": "00:1a:2b:3c:4d:5e"})
        win = "  192.168.1.20          aa-bb-cc-dd-ee-ff     dynamic\n  224.0.0.22   01-00-5e-00-00-16 static"
        self.assertEqual(probes.parse_arp(win), {"192.168.1.20": "aa:bb:cc:dd:ee:ff"})
        lin = "192.168.1.5 dev wlan0 lladdr aa:bb:cc:dd:ee:01 REACHABLE\n192.168.1.6 dev wlan0  FAILED"
        self.assertEqual(probes.parse_arp(lin), {"192.168.1.5": "aa:bb:cc:dd:ee:01"})

    def test_private_mac(self):
        self.assertTrue(probes.is_private_mac("da:a1:19:00:00:01"))
        self.assertFalse(probes.is_private_mac("00:1a:2b:3c:4d:5e"))


def state_with(measures, aps=None, sub=300):
    rooms = [{"id": k, "name": k.title(), "floor": "f", "x": 0, "y": 0, "w": 2, "h": 2} for k, *_ in measures]
    ms = [dict(id=k, room=k, t=i, rssi=r, down=d, band="5", channel=36, lat_gw=3, lat_net=15, loss=0)
          for i, (k, d, r) in enumerate(measures)]
    return {"settings": {"down": sub}, "rooms": rooms, "aps": aps or [], "devices": [], "measurements": ms,
            "nearby": []}


class Diagnose(unittest.TestCase):
    def test_wired_ap_slow_is_not_backhaul(self):
        st = state_with([("kaelder", 288, -38), ("stue", 246, -52), ("kontor", 9, -49)],
                        aps=[{"id": "a", "name": "AP Kontor", "role": "wired", "room": "kontor"}])
        top = diagnose.diagnose(st)["findings"][0]
        self.assertEqual(top["id"], "wiredslow_kontor")
        self.assertIn("kabel", top["why"].lower())

    def test_article_case_backhaul(self):
        st = state_with([("kaelder", 288, -38), ("stue", 246, -52), ("kontor", 9, -49)],
                        aps=[{"id": "a", "name": "Mesh Kontor", "role": "mesh", "room": "kontor"}])
        r = diagnose.diagnose(st)
        top = r["findings"][0]
        self.assertEqual(top["id"], "backhaul_kontor")
        self.assertEqual(top["severity"], "high")
        self.assertIn("Mesh Kontor", top["why"])
        self.assertEqual(r["overall"]["level"], "bad")

    def test_coverage_hole(self):
        r = diagnose.diagnose(state_with([("a", 280, -45), ("b", 20, -78)]))
        self.assertEqual(r["findings"][0]["id"], "coverage_b")

    def test_all_good(self):
        r = diagnose.diagnose(state_with([("a", 280, -45), ("b", 250, -55)]))
        self.assertEqual(r["overall"]["level"], "good")
        self.assertIn("all_good", [f["id"] for f in r["findings"]])

    def test_no_measurements(self):
        r = diagnose.diagnose({"settings": {}, "rooms": [], "aps": [], "devices": [], "measurements": []})
        self.assertEqual(r["findings"][0]["id"], "start")

    def test_subscription_gap(self):
        r = diagnose.diagnose(state_with([("a", 90, -45), ("b", 80, -50)], sub=500))
        self.assertIn("subscription", [f["id"] for f in r["findings"]])

    def test_classify(self):
        self.assertEqual(diagnose.classify({"rssi": -50, "down": 280, "lat_net": 15})["level"], "good")
        self.assertEqual(diagnose.classify({"rssi": -66, "down": 280, "lat_net": 15})["level"], "mid")
        self.assertEqual(diagnose.classify({"rssi": -50, "down": 9, "lat_net": 15})["level"], "bad")
        self.assertEqual(diagnose.classify({"rssi": -50, "down": 200, "loss": 6})["level"], "bad")

    def test_demo_state_runs(self):
        r = diagnose.diagnose(wifi_diagnose.demo_state())
        ids = [f["id"] for f in r["findings"]]
        self.assertIn("backhaul_r6", ids)
        self.assertTrue(any(i.startswith("coverage_r1") for i in ids))


class Survey(unittest.TestCase):
    def setUp(self):
        probes.DEMO = True

    def tearDown(self):
        probes.DEMO = False

    def test_demo_survey_picks_strongest_ap(self):
        aps = [{"id": "a", "name": "Hoved", "role": "main", "bssid": "m", "x": 0.1, "y": 0.5},
               {"id": "b", "name": "Mesh", "role": "mesh", "bssid": "x", "x": 0.9, "y": 0.5}]
        near_main = probes.demo_survey(0.12, 0.5, aps, noise=False)
        near_mesh = probes.demo_survey(0.88, 0.5, aps, noise=False)
        self.assertEqual(near_main["bssid"], "m")
        self.assertEqual(near_mesh["bssid"], "x")
        self.assertGreater(near_main["rssi"], -60)
        self.assertEqual(len(near_main["nearby"]), 2)

    def test_weak_backhaul_limits_speed(self):
        far = [{"id": "a", "role": "main", "bssid": "m", "x": 0.1, "y": 0.7, "name": "H"},
               {"id": "b", "role": "mesh", "bssid": "x", "x": 0.9, "y": 0.2, "name": "M"}]
        near = [dict(far[0]), dict(far[1], x=0.3, y=0.6)]
        d_far = probes.demo_survey(0.9, 0.2, far, speed=True, noise=False)["down"]
        d_near = probes.demo_survey(0.3, 0.6, near, speed=True, noise=False)["down"]
        self.assertLess(d_far, d_near)

    def test_demo_state_has_before_after(self):
        st = wifi_diagnose.demo_state()
        self.assertEqual([s["tag"] for s in st["surveys"]], ["før", "efter"])
        avg = lambda sv: sum(p["down"] for p in sv["points"]) / len(sv["points"])
        self.assertGreater(avg(st["surveys"][1]), avg(st["surveys"][0]))

    def test_demo_plan_has_walls_and_bounds(self):
        pl = wifi_diagnose.demo_state()["plans"]["f2"]
        self.assertGreater(len(pl["walls"]), 5)
        self.assertEqual({w["mat"] for w in pl["walls"]} <= {"beton", "mursten", "gasbeton", "trae", "gips", "glas"}, True)
        for w in pl["walls"]:
            for k in ("x1", "y1", "x2", "y2"):
                self.assertTrue(0 <= w[k] <= 1)
        self.assertGreaterEqual(len(pl["bounds"]["pts"]), 3)

    def test_plan_name_pattern(self):
        ok = wifi_diagnose.PLAN_RE
        self.assertTrue(ok.fullmatch("plan_f3_abc123.jpg"))
        self.assertFalse(ok.fullmatch("../state.json"))
        self.assertFalse(ok.fullmatch("a/b.png"))


class Projects(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.tmp = tempfile.mkdtemp()
        self.old = probes.DATA_DIR
        probes.DATA_DIR = self.tmp
        probes.DEMO = False

    def tearDown(self):
        import shutil
        probes.DATA_DIR = self.old
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_first_run_creates_project_and_migrates_legacy(self):
        import json, os
        with open(os.path.join(self.tmp, "state.json"), "w", encoding="utf-8") as f:
            json.dump({"floors": [{"id": "f1", "name": "Stuen"}]}, f)
        projects.ensure(wifi_diagnose.empty_state)
        lst = projects.listing()
        self.assertEqual(len(lst), 1)
        self.assertEqual(lst[0]["name"], "Mit hjem")
        self.assertEqual(lst[0]["floors"], 1)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "state.json")))

    def test_create_save_switch_delete(self):
        projects.ensure(wifi_diagnose.empty_state)
        a = projects.active()
        b = projects.create(wifi_diagnose.empty_state(), "Hansen", "Familien Hansen", "Eksempelvej 1")
        st = projects.load(a)
        st["floors"].append({"id": "f1", "name": "Stuen"})
        projects.save(st, a)
        self.assertEqual(len(projects.load(b)["floors"]), 0)       # projekterne blandes ikke
        self.assertEqual(len(projects.load(a)["floors"]), 1)
        projects.set_active(b)
        self.assertEqual(projects.active(), b)
        projects.delete(b)
        self.assertFalse(projects.exists(b))
        self.assertEqual(projects.active(), a)                     # falder tilbage til et eksisterende
        self.assertIsNone(projects.save({}, b))                    # gemmer ikke i et slettet projekt

    def test_meta_cannot_be_overwritten_by_state_save(self):
        projects.ensure(wifi_diagnose.empty_state)
        a = projects.active()
        projects.update_meta(a, name="Kontor", address="Havnegade 12")
        st = projects.load(a)
        st["project"]["name"] = "HACK"
        projects.save(st, a)
        self.assertEqual(projects.load(a)["project"]["name"], "Kontor")

    def test_duplicate_export_import_keep_plans_separate(self):
        import os, base64
        projects.ensure(wifi_diagnose.empty_state)
        a = projects.active()
        pd = os.path.join(self.tmp, "plans"); os.makedirs(pd, exist_ok=True)
        with open(os.path.join(pd, "plan_x.svg"), "wb") as f:
            f.write(b"<svg xmlns='http://www.w3.org/2000/svg'/>")
        st = projects.load(a); st["plans"]["f1"] = {"file": "plan_x.svg", "w": 10, "h": 10}; projects.save(st, a)
        d = projects.duplicate(a)
        fd = projects.load(d)["plans"]["f1"]["file"]
        self.assertNotEqual(fd, "plan_x.svg")
        self.assertTrue(os.path.exists(os.path.join(pd, fd)))
        projects.delete(a)                                         # kopiens fil skal overleve
        self.assertTrue(os.path.exists(os.path.join(pd, fd)))
        self.assertFalse(os.path.exists(os.path.join(pd, "plan_x.svg")))
        data = projects.export(d)
        self.assertIn(fd, data["files"])
        n = projects.import_(data)
        fi = projects.load(n)["plans"]["f1"]["file"]
        self.assertTrue(projects.PLAN_RE.fullmatch(fi))
        with self.assertRaises(ValueError):
            projects.import_({"format": "andet"})

    def test_bad_ids_rejected(self):
        for bad in ("../x", "p123", "", "p0000000g"):
            self.assertFalse(projects.exists(bad))


class PlanPoints(unittest.TestCase):
    def test_plan_points_count_as_room_measurement(self):
        st = {"settings": {}, "floors": [{"id": "f1", "name": "Stue"}], "aps": [], "devices": [], "measurements": [], "nearby": [],
              "rooms": [{"id": "r1", "floor": "f1", "name": "Stue", "x": 0, "y": 0, "w": 4, "h": 4, "plan": {"floor": "f1", "x": 0.0, "y": 0.0, "w": 0.5, "h": 0.5}},
                        {"id": "r2", "floor": "f1", "name": "Køkken", "x": 4, "y": 0, "w": 4, "h": 4, "plan": {"floor": "f1", "x": 0.5, "y": 0.0, "w": 0.5, "h": 0.5}}],
              "surveys": [{"id": "s1", "floor": "f1", "points": [{"x": 0.2, "y": 0.2, "t": 1, "rssi": -55}, {"x": 0.3, "y": 0.1, "t": 2, "rssi": -57}]}]}
        got = diagnose.plan_room_measurements(st)
        self.assertEqual([m["room"] for m in got], ["r1"])
        self.assertEqual(got[0]["n"], 2)
        self.assertEqual(got[0]["rssi"], -56)
        st["measurements"] = [{"id": "m", "room": "r1", "t": 5, "rssi": -60}]
        self.assertEqual(diagnose.plan_room_measurements(st), [])  # fuld måling vinder


class Speed(unittest.TestCase):
    def test_server_order_and_fallback_list(self):
        old = probes.SPEED_PREF
        try:
            probes.SPEED_PREF = "ovh"
            self.assertEqual(probes.speed_order()[0], "ovh")
            probes.SPEED_PREF = "auto"
            self.assertEqual(probes.speed_order()[0], "cloudflare")
            self.assertEqual(set(probes.speed_order()), {"cloudflare", "dotsrc", "one", "ovh"})
        finally:
            probes.SPEED_PREF = old

    def test_all_servers_down_gives_errors_not_crash(self):
        import unittest.mock as mock
        with mock.patch.object(probes, "_probe", return_value=(False, None, "timed out")):
            r = probes.speed_down_info()
            self.assertIsNone(r["mbit"])
            self.assertEqual(len(r["errors"]), 4)
            u = probes.speed_up_info()
            self.assertIsNone(u["mbit"])
            self.assertTrue(u["errors"])


class AntennaPatterns(unittest.TestCase):
    def test_patterns_are_complete(self):
        import re
        html = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dashboard.html"), encoding="utf-8").read()
        ant = json.loads(re.search(r"const ANT = (\{.*?\});\n", html, re.S).group(1))
        keys = re.findall(r'\{k: "([a-z0-9]+)", n: "', html)
        self.assertIn("fap431f", keys)
        for k in keys:
            if not k.startswith("fap") and k not in ant:
                continue   # UniFi-modeller uden målt mønster bruger et forenklet mønster
            self.assertIn(k, ant, k)
            for arr in ("a5", "e5", "a24", "e24"):
                self.assertEqual(len(ant[k][arr]), 72, k + arr)
                self.assertAlmostEqual(max(ant[k][arr]), 0, places=3, msg=k + arr)


class FakeUnifi(BaseHTTPRequestHandler):
    """Efterligner UniFi Network Integration API v1 (kun de kald programmet bruger)."""
    SITES = [{"id": "s1", "name": "Default"}]
    def log_message(self, *a):
        pass
    def do_GET(self):
        if self.headers.get("X-API-KEY") != "good":
            self.send_response(401); self.end_headers(); return
        p = self.path.split("?")[0].replace("/proxy/network/integration/v1", "")
        devs = [{"id": "d1", "name": "Stue", "model": "U7 Pro", "macAddress": "AA:BB:CC:00:00:01", "state": "ONLINE", "features": ["accessPoint"]},
                {"id": "d2", "name": "Switch", "model": "USW Lite 8", "macAddress": "AA:BB:CC:00:00:09", "features": ["switching"]},
                {"id": "d3", "name": "Kontor", "model": "U6 Long-Range", "macAddress": "AA:BB:CC:00:00:02", "features": ["accessPoint"]}]
        det = {"d1": {"interfaces": {"radios": [{"frequencyGHz": 2.4, "channel": 6, "channelWidthMHz": 20}, {"frequencyGHz": 5, "channel": 36, "channelWidthMHz": 80}, {"frequencyGHz": 6, "channel": 37, "channelWidthMHz": 160}]}},
               "d3": {"interfaces": {"radios": [{"frequencyGHz": 5, "channel": 149, "channelWidthMHz": 80}]}}}
        body = {"/sites": {"data": self.SITES}, "/sites/s1/devices": {"data": devs}, "/sites/s1/clients": {"data": [{"uplinkDeviceId": "d1"}, {"uplinkDeviceId": "d1"}, {"uplinkDeviceId": "d3"}]}}
        if p.startswith("/sites/s1/devices/"):
            b = dict(next(d for d in devs if d["id"] == p.rsplit("/", 1)[1]), **det.get(p.rsplit("/", 1)[1], {}))
        elif p in body:
            b = body[p]
        else:
            self.send_response(404); self.end_headers(); return
        raw = json.dumps(b).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)


class Unifi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), FakeUnifi)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = "http://127.0.0.1:%d" % cls.srv.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_fetch_aps_radios_and_clients(self):
        r = unifi.fetch(self.url, "good")
        self.assertEqual(r["site"], "s1")
        self.assertEqual([a["name"] for a in r["aps"]], ["Stue", "Kontor"])   # switchen er sorteret fra
        stue = r["aps"][0]
        self.assertEqual(stue["mac"], "aa:bb:cc:00:00:01")
        self.assertEqual({x["band"]: x["ch"] for x in stue["radios"]}, {"2.4": 6, "5": 36, "6": 37})
        self.assertEqual(stue["clients"], 2)
        self.assertEqual(r["aps"][1]["clients"], 1)

    def test_bad_key_and_bad_address_give_danish_errors(self):
        with self.assertRaises(unifi.UnifiError) as e:
            unifi.fetch(self.url, "wrong")
        self.assertIn("API-nøglen", str(e.exception))
        with self.assertRaises(unifi.UnifiError):
            unifi.fetch("", "good")
        with self.assertRaises(unifi.UnifiError) as e:
            unifi.fetch("http://127.0.0.1:1", "good")
        self.assertIn("Kunne ikke nå", str(e.exception))

    def test_several_sites_returns_list_first(self):
        FakeUnifi.SITES = [{"id": "s1", "name": "Default"}, {"id": "s2", "name": "Lager"}]
        try:
            r = unifi.fetch(self.url, "good")
            self.assertIsNone(r["site"])
            self.assertEqual(len(r["sites"]), 2)
            self.assertEqual(len(unifi.fetch(self.url, "good", "s1")["aps"]), 2)
        finally:
            FakeUnifi.SITES = [{"id": "s1", "name": "Default"}]


class AppWindow(unittest.TestCase):
    def test_open_ui_falls_back_to_tab(self):
        import wifi_diagnose
        from unittest import mock
        with mock.patch.object(wifi_diagnose, "app_browsers", return_value=[]), mock.patch.object(wifi_diagnose.webbrowser, "open") as wo:
            self.assertEqual(wifi_diagnose.open_ui("http://127.0.0.1:1/"), "tab"); wo.assert_called_once()

    def test_open_ui_uses_app_mode(self):
        import wifi_diagnose
        from unittest import mock
        with mock.patch.object(wifi_diagnose, "app_browsers", return_value=["/x/msedge"]), mock.patch.object(wifi_diagnose.subprocess, "Popen") as po:
            self.assertEqual(wifi_diagnose.open_ui("http://127.0.0.1:1/"), "app")
            self.assertIn("--app=http://127.0.0.1:1/?app=1", po.call_args[0][0])


class Changelog(unittest.TestCase):
    def test_reads_latest_versions(self):
        import version
        vs = wifi_diagnose.read_changelog()
        self.assertTrue(vs)
        self.assertEqual(vs[0]["v"], version.VERSION)
        self.assertTrue(all(v["items"] for v in vs))


class OcrAssets(unittest.TestCase):
    def test_ocr_files_are_bundled(self):
        for f in wifi_diagnose.OCR_ASSETS:
            self.assertTrue(os.path.getsize(os.path.join(wifi_diagnose.HERE, "assets", "ocr", f)) > 10000, f)


class Brand(unittest.TestCase):
    def test_brand_roundtrip_and_validation(self):
        import tempfile, wifi_diagnose, probes
        old = probes.DATA_DIR
        with tempfile.TemporaryDirectory() as d:
            probes.DATA_DIR = d
            try:
                b = wifi_diagnose.save_brand({"logo": "data:image/png;base64,AAA", "color": "#0f766e", "name": " Firma ", "bad": "x", "footer": False})
                self.assertEqual(b, {"logo": "data:image/png;base64,AAA", "color": "#0f766e", "name": "Firma", "footer": False})
                self.assertEqual(wifi_diagnose.load_brand(), b)
                b = wifi_diagnose.save_brand({"logo": "javascript:alert(1)", "color": "red"})
                self.assertNotIn("logo", b); self.assertNotIn("color", b)
            finally:
                probes.DATA_DIR = old


if __name__ == "__main__":
    unittest.main()
