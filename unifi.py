"""Valgfri hentning af access points fra en UniFi-controller (UniFi Network, officielt Integration API).

Bruges kun, hvis brugeren selv indtaster adresse og API-nøgle. Programmet virker fuldt ud uden.
Kun læsning: der sendes aldrig ændringer til controlleren.

API-nøglen oprettes i UniFi Network under Indstillinger > Control Plane > Integrations (navnet varierer lidt mellem versioner).
Kaldene følger UniFi's Integration API v1: /proxy/network/integration/v1/... på UniFi OS-konsoller (UDM, UCG, Cloud Key Gen2+)
og /integration/v1/... på selvhostet UniFi Network.
"""
import json
import ssl
import urllib.error
import urllib.request
from urllib.parse import urlparse, quote

PREFIXES = ("/proxy/network/integration/v1", "/integration/v1")
TIMEOUT = 8


class UnifiError(Exception):
    pass


def _base(url):
    url = (url or "").strip().rstrip("/")
    if not url:
        raise UnifiError("Skriv controllerens adresse, fx https://192.168.1.1")
    if "://" not in url:
        url = "https://" + url
    u = urlparse(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise UnifiError("Adressen ser ikke rigtig ud. Skriv fx https://192.168.1.1")
    return f"{u.scheme}://{u.netloc}"


def _get(base, path, key, insecure):
    req = urllib.request.Request(base + path, headers={"X-API-KEY": key, "Accept": "application/json"})
    ctx = None
    if base.startswith("https://"):
        ctx = ssl.create_default_context()
        if insecure:
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as r:
            return json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise UnifiError("API-nøglen blev afvist. Tjek at nøglen er kopieret helt, og at den er lavet i UniFi Network.") from None
        if e.code == 404:
            raise FileNotFoundError(path) from None
        raise UnifiError(f"Controlleren svarede med fejl {e.code}.") from None
    except ssl.SSLError:
        raise UnifiError("Certifikatet kunne ikke godkendes. Sæt hak i 'Accepter selvsigneret certifikat', hvis det er jeres egen controller.") from None
    except (urllib.error.URLError, OSError, ValueError) as e:
        reason = getattr(e, "reason", e)
        if isinstance(reason, ssl.SSLError):
            raise UnifiError("Certifikatet kunne ikke godkendes. Sæt hak i 'Accepter selvsigneret certifikat', hvis det er jeres egen controller.") from None
        raise UnifiError("Kunne ikke nå controlleren. Tjek adressen, og at computeren er på samme netværk.") from None


def _items(resp):
    if isinstance(resp, list):
        return resp
    if isinstance(resp, dict):
        return resp.get("data") or []
    return []


def _radios(dev):
    out = []
    for r in ((dev.get("interfaces") or {}).get("radios") or []):
        ghz = r.get("frequencyGHz")
        try:
            ghz = float(ghz)
        except (TypeError, ValueError):
            ghz = None
        band = None if ghz is None else ("2.4" if ghz < 3 else "6" if ghz >= 5.9 else "5")
        out.append({"band": band, "ch": r.get("channel"), "width": r.get("channelWidthMHz"), "std": r.get("wlanStandard")})
    return out


def fetch(url, key, site=None, insecure=True):
    """Returnerer {"sites": [...], "site": id, "aps": [...]}. Hvis der er flere sites og intet er valgt, kommer kun listen."""
    base, key = _base(url), (key or "").strip()
    if not key:
        raise UnifiError("Indsæt API-nøglen fra UniFi Network.")
    prefix, sites = None, None
    for p in PREFIXES:
        try:
            sites = _items(_get(base, p + "/sites?limit=200", key, insecure))
            prefix = p
            break
        except FileNotFoundError:
            continue
    if prefix is None:
        raise UnifiError("Controlleren har ikke UniFi's officielle API. Det kræver en nyere UniFi Network (9.x eller nyere).")
    sites = [{"id": s.get("id"), "name": s.get("name") or s.get("internalReference") or "Site"} for s in sites if s.get("id")]
    if not sites:
        raise UnifiError("Der blev ikke fundet nogen sites på controlleren.")
    if not site:
        if len(sites) > 1:
            return {"sites": sites, "site": None, "aps": []}
        site = sites[0]["id"]
    if site not in {s["id"] for s in sites}:
        raise UnifiError("Det valgte site findes ikke længere.")
    sp = f"{prefix}/sites/{quote(str(site), safe='')}"
    devs = _items(_get(base, sp + "/devices?limit=200", key, insecure))
    aps = []
    for d in devs:
        feats = [str(f).lower() for f in (d.get("features") or [])]
        if not any("accesspoint" in f.replace("_", "") for f in feats):
            continue
        det = d
        try:
            det = _get(base, f"{sp}/devices/{quote(str(d.get('id')), safe='')}", key, insecure) or d
        except (UnifiError, FileNotFoundError):
            pass
        aps.append({"id": d.get("id"), "name": d.get("name") or d.get("model") or "Access point", "model": d.get("model") or "",
                    "mac": (d.get("macAddress") or "").lower(), "ip": d.get("ipAddress"), "state": d.get("state"),
                    "radios": _radios(det), "clients": 0})
    try:
        clients = _items(_get(base, sp + "/clients?limit=1000", key, insecure))
        by = {}
        for c in clients:
            up = c.get("uplinkDeviceId") or (c.get("access") or {}).get("uplinkDeviceId")
            if up:
                by[up] = by.get(up, 0) + 1
        for a in aps:
            a["clients"] = by.get(a["id"], 0)
    except (UnifiError, FileNotFoundError):
        pass
    return {"sites": sites, "site": site, "aps": aps}
