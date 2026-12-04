"""Projekt-lagring: ét projekt pr. kunde eller adresse.

Hvert projekt er en JSON-fil i data/projects/<id>.json (i demo-tilstand data/demo_projects/).
Plantegninger ligger i data/plans/ og hører til det projekt, der peger på dem.
"""
import base64
import json
import os
import re
import threading
import time
import uuid

import probes

LOCK = threading.RLock()
PID_RE = re.compile(r"p[0-9a-f]{8}")
PLAN_RE = re.compile(r"[A-Za-z0-9_-]{1,60}\.(jpg|png|svg|webp)")
DATAURL_RE = re.compile(r"data:image/(jpeg|png|svg\+xml|webp);base64,([A-Za-z0-9+/=\s]+)")
EXT = {"jpeg": "jpg", "png": "png", "svg+xml": "svg", "webp": "webp"}
MIME = {"jpg": "jpeg", "png": "png", "svg": "svg+xml", "webp": "webp"}
LISTS = ("floors", "rooms", "aps", "devices", "measurements", "nearby", "surveys", "log")


def _dir():
    d = os.path.join(probes.DATA_DIR, "demo_projects" if probes.DEMO else "projects")
    os.makedirs(d, exist_ok=True)
    return d


def _plans_dir():
    d = os.path.join(probes.DATA_DIR, "plans")
    os.makedirs(d, exist_ok=True)
    return d


def _path(pid):
    if not PID_RE.fullmatch(str(pid)):
        raise ValueError("ugyldigt projekt-id")
    return os.path.join(_dir(), pid + ".json")


def _read(pid):
    with open(_path(pid), encoding="utf-8") as f:
        return json.load(f)


def _write(pid, st):
    path = _path(pid)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def exists(pid):
    try:
        return os.path.exists(_path(pid))
    except ValueError:
        return False


def ids():
    return [f[:-5] for f in os.listdir(_dir()) if f.endswith(".json") and PID_RE.fullmatch(f[:-5])]


def _meta(pid, name, customer="", address="", note="", created=None):
    t = time.time()
    return {"id": pid, "name": (name or "Nyt projekt").strip()[:80], "customer": (customer or "").strip()[:80],
            "address": (address or "").strip()[:120], "note": (note or "").strip()[:500],
            "created": created or t, "updated": t}


def _normalize(st):
    if not isinstance(st, dict):
        st = {}
    for k in LISTS:
        if not isinstance(st.get(k), list):
            st[k] = []
    for k in ("settings", "net", "plans"):
        if not isinstance(st.get(k), dict):
            st[k] = {}
    return st


def create(state, name, customer="", address="", note=""):
    with LOCK:
        pid = "p" + uuid.uuid4().hex[:8]
        st = _normalize(dict(state or {}))
        st["project"] = _meta(pid, name, customer, address, note)
        _write(pid, st)
        return pid


def summary(pid, st):
    m = st.get("project") or {}
    pts = sum(len(s.get("points", [])) for s in st.get("surveys", []) if isinstance(s, dict))
    plans = [(fl, p.get("file")) for fl, p in (st.get("plans") or {}).items() if isinstance(p, dict) and p.get("file")]
    with_pts = {s.get("floor") for s in st.get("surveys", []) if isinstance(s, dict) and s.get("points")}
    thumb = next((f for fl, f in plans if fl in with_pts), plans[0][1] if plans else None)
    return {"id": pid, "name": m.get("name") or "Uden navn", "customer": m.get("customer", ""),
            "address": m.get("address", ""), "note": m.get("note", ""), "created": m.get("created"),
            "updated": m.get("updated"), "floors": len(st.get("floors", [])), "rooms": len(st.get("rooms", [])),
            "measurements": len(st.get("measurements", [])), "points": pts, "surveys": len(st.get("surveys", [])),
            "plans": len(plans), "thumb": thumb}


def listing():
    out = []
    with LOCK:
        for pid in ids():
            try:
                out.append(summary(pid, _read(pid)))
            except Exception:
                continue
    out.sort(key=lambda p: p.get("updated") or 0, reverse=True)
    return out


def _index_path():
    return os.path.join(_dir(), "_index.json")


def active():
    with LOCK:
        try:
            with open(_index_path(), encoding="utf-8") as f:
                pid = json.load(f).get("active")
            if pid and exists(pid):
                return pid
        except Exception:
            pass
        lst = listing()
        if lst:
            set_active(lst[0]["id"])
            return lst[0]["id"]
        return None


def set_active(pid):
    if not exists(pid):
        raise ValueError("projektet findes ikke")
    with LOCK:
        with open(_index_path(), "w", encoding="utf-8") as f:
            json.dump({"active": pid}, f)


def load(pid=None):
    with LOCK:
        pid = pid or active()
        st = _normalize(_read(pid))
        st.setdefault("project", _meta(pid, "Mit projekt"))
        st["project"]["id"] = pid
        return st


def save(state, pid=None):
    """Gemmer i det angivne projekt (eller det aktive). Returnerer id, eller None hvis projektet er væk."""
    with LOCK:
        pid = pid if pid and exists(pid) else (None if pid else active())
        if not pid:
            return None
        old = _read(pid)
        st = _normalize(dict(state))
        meta = old.get("project") or _meta(pid, "Mit projekt")
        meta["updated"] = time.time()
        st["project"] = meta
        _write(pid, st)
        return pid


def update_meta(pid, name=None, customer=None, address=None, note=None):
    with LOCK:
        st = _read(pid)
        m = st.get("project") or _meta(pid, "Mit projekt")
        for k, v, n in (("name", name, 80), ("customer", customer, 80), ("address", address, 120), ("note", note, 500)):
            if v is not None:
                m[k] = str(v).strip()[:n]
        if not m.get("name"):
            m["name"] = m.get("address") or m.get("customer") or "Nyt projekt"
        m["updated"] = time.time()
        st["project"] = m
        _write(pid, st)


def _files_of(st):
    return {p["file"] for p in (st.get("plans") or {}).values() if isinstance(p, dict) and PLAN_RE.fullmatch(str(p.get("file", "")))}


def duplicate(pid, name=None):
    with LOCK:
        st = load(pid)
        m = st["project"]
        new = json.loads(json.dumps(st))
        for fl, p in (new.get("plans") or {}).items():
            f = p.get("file") if isinstance(p, dict) else None
            if f and PLAN_RE.fullmatch(f):
                src = os.path.join(_plans_dir(), f)
                ext = f.rsplit(".", 1)[-1]
                nf = f"plan_{uuid.uuid4().hex[:10]}.{ext}"
                if os.path.exists(src):
                    with open(src, "rb") as a, open(os.path.join(_plans_dir(), nf), "wb") as b:
                        b.write(a.read())
                    p["file"] = nf
        return create(new, name or (m.get("name", "Projekt") + " (kopi)"), m.get("customer", ""), m.get("address", ""), m.get("note", ""))


def delete(pid):
    """Sletter projektet og de plantegninger, ingen andre projekter bruger."""
    with LOCK:
        st = _read(pid)
        mine = _files_of(st)
        os.remove(_path(pid))
        used = set()
        for other in ids():
            try:
                used |= _files_of(_read(other))
            except Exception:
                pass
        for f in mine - used:
            try:
                os.remove(os.path.join(_plans_dir(), f))
            except OSError:
                pass
        try:
            with open(_index_path(), encoding="utf-8") as f:
                was = json.load(f).get("active")
        except Exception:
            was = None
        if was == pid:
            try:
                os.remove(_index_path())
            except OSError:
                pass


def export(pid):
    with LOCK:
        st = load(pid)
        files = {}
        for f in _files_of(st):
            path = os.path.join(_plans_dir(), f)
            if os.path.exists(path):
                with open(path, "rb") as fh:
                    files[f] = f"data:image/{MIME[f.rsplit('.', 1)[-1]]};base64," + base64.b64encode(fh.read()).decode()
        return {"format": "wifi-diagnose-project", "version": 2, "exported": time.time(), "state": st, "files": files}


def import_(data):
    if not isinstance(data, dict) or data.get("format") != "wifi-diagnose-project" or not isinstance(data.get("state"), dict):
        raise ValueError("Filen er ikke en eksporteret Wi-Fi-diagnose-projektfil")
    with LOCK:
        st = _normalize(data["state"])
        mapping = {}
        for name, url in (data.get("files") or {}).items():
            m = DATAURL_RE.fullmatch(str(url))
            if not PLAN_RE.fullmatch(str(name)) or not m:
                continue
            try:
                raw = base64.b64decode(m.group(2))
            except Exception:
                continue
            new = f"imp_{uuid.uuid4().hex[:8]}_{name.rsplit('.', 1)[0][:30]}.{EXT[m.group(1)]}"
            with open(os.path.join(_plans_dir(), new), "wb") as fh:
                fh.write(raw)
            mapping[name] = new
        for fl in list((st.get("plans") or {}).keys()):
            p = st["plans"][fl]
            if isinstance(p, dict) and p.get("file") in mapping:
                p["file"] = mapping[p["file"]]
            else:
                del st["plans"][fl]
        m = st.get("project") if isinstance(st.get("project"), dict) else {}
        return create(st, m.get("name") or "Importeret projekt", m.get("customer", ""), m.get("address", ""), m.get("note", ""))


def ensure(make_empty, make_demo=None):
    """Sørger for, at der altid er mindst ét projekt. Flytter en gammel data/state.json ind som første projekt."""
    with LOCK:
        if ids():
            return
        legacy = os.path.join(probes.DATA_DIR, "state.json")
        if probes.DEMO and make_demo:
            first = None
            for st, name, cust, addr in make_demo():
                pid = create(st, name, cust, addr)
                first = first or pid
            set_active(first)
        elif not probes.DEMO and os.path.exists(legacy):
            try:
                with open(legacy, encoding="utf-8") as f:
                    pid = create(json.load(f), "Mit hjem")
                os.replace(legacy, legacy + ".migreret")
            except Exception:
                pid = create(make_empty(), "Mit første projekt")
            set_active(pid)
        else:
            set_active(create(make_empty(), "Mit første projekt"))
