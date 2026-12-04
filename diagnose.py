"""Diagnosemotor: finder sandsynlig årsag til dårligt Wi-Fi ud fra målingerne.

Ren funktion af tilstanden (rum, målinger, AP'er, enheder), så den kan testes.
"""

SEV_ORDER = {"high": 0, "med": 1, "low": 2, "ok": 3}


def latest_by_room(measurements):
    out = {}
    for m in sorted(measurements, key=lambda x: x.get("t", 0)):
        if m.get("room"):
            out[m["room"]] = m
    return out


def classify(m, sub_down=None):
    """God / Middel / Dårlig for én måling, med begrundelser."""
    rssi, down = m.get("rssi"), m.get("down")
    loss = m.get("loss") or 0
    if loss >= 100 and m.get("lat_net") is None and m.get("lat_gw") is None:
        loss = 0  # ingen svar = blokeret ping, ikke tab
    lat = m.get("lat_net") if m.get("lat_net") is not None else m.get("lat_gw")
    speed_ok = 0.6 * sub_down if sub_down else 100
    speed_bad = max(25, 0.15 * sub_down) if sub_down else 25
    bad, mid = [], []
    if rssi is not None:
        if rssi < -72:
            bad.append("Svagt signal")
        elif rssi < -62:
            mid.append("Middel signal")
    if down is not None:
        if down < speed_bad:
            bad.append("Meget lav hastighed")
        elif down < speed_ok:
            mid.append("Hastigheden er under det forventede")
    if loss >= 5:
        bad.append("Pakketab")
    elif loss >= 1:
        mid.append("Lidt pakketab")
    if lat is not None:
        if lat >= 100:
            bad.append("Høj svartid")
        elif lat >= 40:
            mid.append("Svartid lidt høj")
    if bad:
        return {"level": "bad", "reasons": bad + mid}
    if mid:
        return {"level": "mid", "reasons": mid}
    return {"level": "good", "reasons": []}


def _rooms(state):
    return {r["id"]: r for r in state.get("rooms", [])}


def _name(rooms, rid):
    return rooms.get(rid, {}).get("name", "rummet")


def _fmt(v):
    return f"{round(v)}" if v is not None else "?"


def plan_room_measurements(state):
    """Punkter målt på plantegningen tæller som måling i det rum, de ligger i (kun hvor rummet ikke har en fuld måling)."""
    have = {m.get("room") for m in state.get("measurements", []) if m.get("room")}
    rooms = [r for r in state.get("rooms", []) if isinstance(r.get("plan"), dict)]
    by = {}
    for sv in state.get("surveys", []):
        for p in sv.get("points", []):
            if p.get("rssi") is None:
                continue
            best = None
            for r in rooms:
                q = r["plan"]
                if (q.get("floor") or r.get("floor")) != sv.get("floor") or r["id"] in have:
                    continue
                if q["x"] <= p["x"] <= q["x"] + q["w"] and q["y"] <= p["y"] <= q["y"] + q["h"]:
                    area = q["w"] * q["h"]
                    if best is None or area < best[0]:
                        best = (area, r["id"])
            if best:
                by.setdefault(best[1], []).append(p)
    out = []
    for rid, ps in by.items():
        gw = [p["lat_gw"] for p in ps if p.get("lat_gw") is not None]
        dn = [p["down"] for p in ps if p.get("down") is not None]
        out.append({"id": "plan:" + rid, "room": rid, "t": max(p.get("t") or 0 for p in ps), "src": "plan", "n": len(ps),
                    "rssi": round(sum(p["rssi"] for p in ps) / len(ps)),
                    "lat_gw": sum(gw) / len(gw) if gw else None, "down": sum(dn) / len(dn) if dn else None})
    return out


def diagnose(state):
    settings = state.get("settings", {})
    sub = settings.get("down") or None
    rooms = _rooms(state)
    aps = state.get("aps", [])
    latest = latest_by_room(state.get("measurements", []) + plan_room_measurements(state))
    findings = []

    def add(fid, sev, title, why, action, room_ids=None):
        findings.append({"id": fid, "severity": sev, "title": title, "why": why,
                         "action": action, "rooms": room_ids or []})

    room_status = {rid: {**classify(m, sub), "m": m} for rid, m in latest.items()}

    if not latest:
        add("start", "low", "Mål først et par rum",
            "Der er ingen målinger endnu, så der er intet at drage konklusioner af.",
            ["Gå til Hus, vælg et rum og tryk Mål her.",
             "Start gerne i rummet hvor hovedpunktet står, og gå derefter videre til rummene med problemer."])
        return {"overall": {"level": "mid", "title": "Ikke målt endnu",
                            "text": "Mål mindst to rum for at få en vurdering."},
                "findings": findings, "room_status": room_status}

    downs = [m["down"] for m in latest.values() if m.get("down") is not None]
    best = max(downs) if downs else None

    # 1) Fuldt signal men lav hastighed: typisk svagt link bag om et mesh-punkt
    backhaul = set()
    if best and best >= 60:
        for rid, m in latest.items():
            if m.get("rssi") is not None and m["rssi"] >= -60 and m.get("down") is not None \
                    and m["down"] < 0.35 * best:
                backhaul.add(rid)
                nodes = [a for a in aps if a.get("room") == rid and a.get("role") == "mesh"]
                wnodes = [a for a in aps if a.get("room") == rid and a.get("role") == "wired"]
                if wnodes and not nodes:
                    add("wiredslow_" + rid, "high",
                        f"{_name(rooms, rid)}: fuldt signal, men kun {_fmt(m['down'])} Mbit",
                        f"Signalet fra det kablede AP ({wnodes[0]['name']}) er stærkt ({_fmt(m['rssi'])} dBm), "
                        f"men hastigheden er langt under det bedste rum ({_fmt(best)} Mbit). Når AP'et sidder på kabel, "
                        "ligger problemet typisk i kablet, switch-porten eller AP'ets kanalbredde, ikke i Wi-Fi-signalet.",
                        ["Tjek at kablet er Cat5e/Cat6 og uden knæk, og at porten kører 1 Gbit (ikke 100 Mbit).",
                         "Prøv en anden port eller et andet kabel, og tjek PoE-budgettet på switchen.",
                         "Tjek at AP'et ikke deler kanal med nabo-AP'et. Se Kanaloversigten."],
                        [rid])
                    continue
                who = f"mesh-punktet ({nodes[0]['name']})" if nodes else "punktet der dækker rummet"
                add("backhaul_" + rid, "high",
                    f"{_name(rooms, rid)}: fuldt signal, men kun {_fmt(m['down'])} Mbit",
                    f"Signalet fra {who} er stærkt ({_fmt(m['rssi'])} dBm), så problemet ligger ikke "
                    f"mellem din enhed og punktet. Det bedste rum når {_fmt(best)} Mbit. "
                    "Forskellen passer med et svagt link tilbage til hovedpunktet, hvor punktet selv "
                    "kun får en brøkdel af hastigheden.",
                    ["Flyt mesh-punktet tættere på hovedpunktet. Et godt sted har -60 dBm eller bedre "
                     "fra hovedpunktet. Brug Flyt-guiden og se tallet live.",
                     "Kan hovedpunktet flyttes mere centralt, fx i kælderen på kabel, hjælper det ofte mere "
                     "end ekstra punkter.",
                     "Kan du trække netværkskabel til mesh-punktet, forsvinder problemet helt.",
                     "Tjek at punktet ikke står bag metal, i skab eller bag et spejl."],
                    [rid])

    # 2) Dækningshul
    for rid, m in latest.items():
        if rid in backhaul or m.get("rssi") is None or m["rssi"] >= -70:
            continue
        sev = "high" if m["rssi"] < -75 else "med"
        add("coverage_" + rid, sev,
            f"{_name(rooms, rid)}: svag dækning ({_fmt(m['rssi'])} dBm)",
            "Signalet er for svagt til stabil hastighed. Væg, etageadskillelse eller afstand dæmper det.",
            ["Placér et mesh-punkt mellem hovedpunktet og rummet, dér hvor det stadig får -60 dBm eller "
             "bedre fra hovedpunktet. Ikke inde i rummet med dårligt signal.",
             "Er der kælder, stue og 1. sal, giver ét punkt per etage tæt på trappen ofte bedst dækning.",
             "Sidder hovedpunktet lavt eller i et hjørne, så prøv en mere central og højere placering."],
            [rid])

    # 3) Stærkt signal men 2,4 GHz
    for rid, m in latest.items():
        if m.get("band") == "2.4" and m.get("rssi") is not None and m["rssi"] >= -65 \
                and m.get("down") is not None and m["down"] < (0.4 * sub if sub else 80):
            add("band24_" + rid, "med", f"{_name(rooms, rid)}: din enhed sidder på 2,4 GHz",
                "2,4 GHz er langsommere og mere belastet end 5 GHz, selv med stærkt signal.",
                ["Giv 5 GHz-nettet et eget navn i routeren og forbind enheden til det.",
                 "Slå 'band steering' til, hvis dit udstyr har det."], [rid])

    # 4) Kanalbelastning (naboer)
    own = latest[max(latest, key=lambda r: latest[r].get("t", 0))]
    own_ch, own_band = own.get("channel"), own.get("band")
    if own_ch and state.get("nearby"):
        bssids = {a.get("bssid") for a in aps if a.get("bssid")} | {own.get("bssid")}
        near = []
        for n in state["nearby"]:
            if n.get("bssid") in bssids or n.get("channel") is None or n.get("band") != own_band:
                continue
            if (n.get("rssi") is not None and n["rssi"] < -75):
                continue
            span = 4 if own_band == "2.4" else 0
            if abs(n["channel"] - own_ch) <= span:
                near.append(n)
        if len(near) >= 3:
            add("channel", "med", f"{len(near)} nabonetværk deler kanal {own_ch}",
                "Flere stærke netværk på samme kanal skal dele sendetiden, og det giver svingende hastighed.",
                ["Skift kanal i routeren eller mesh-appen. På 2,4 GHz bruges kun 1, 6 eller 11.",
                 "På 5 GHz er 36, 40, 44 og 48 ofte mindst belastet."])

    # 5) Svartid og pakketab
    shaky = [rid for rid, m in latest.items()
             if m.get("rssi") is not None and m["rssi"] >= -65
             and ((m.get("lat_gw") or 0) >= 20 or (m.get("loss") or 0) >= 2)]
    if shaky:
        add("noise", "med", "Uro på Wi-Fi'et trods fint signal",
            "Høj svartid til routeren eller pakketab ved godt signal tyder på interferens eller overbelastning.",
            ["Skift kanal. Flyt punktet væk fra mikroovn, DECT-telefon og store metalflader.",
             "Tjek om en enhed trækker meget (backup, streaming) mens du måler."], shaky)
    slow_line = [rid for rid, m in latest.items()
                 if (m.get("lat_gw") is not None and m["lat_gw"] < 10) and (m.get("lat_net") or 0) >= 60]
    if slow_line:
        add("line", "med", "Høj svartid til internettet selv tæt på routeren",
            "Routeren svarer hurtigt, men turen ud på internettet er langsom. Det peger på linjen eller udbyderen.",
            ["Genstart modem og router og mål igen.",
             "Mål med kabel direkte i routeren for at udelukke Wi-Fi.",
             "Kontakt udbyderen, hvis det fortsætter."], slow_line)

    # 6) Abonnement
    if sub and best is not None and best < 0.5 * sub:
        pct = round(100 * best / sub)
        add("subscription", "high" if pct < 30 else "med",
            f"Selv det bedste rum når kun {pct} % af abonnementet",
            f"Højeste måling er {_fmt(best)} Mbit mod {_fmt(sub)} Mbit i abonnementet. Det er ikke kun et "
            "placeringsproblem.",
            ["Mål med kabel direkte i routeren. Er hastigheden også lav dér, ligger fejlen i linje eller router.",
             "Er routeren fra udbyderen gammel, så bed om en nyere (Wi-Fi 6 eller nyere).",
             "Tjek om mesh-systemet har en 100 Mbit-port, der bremser."])

    # 7) Enheder
    flagged = [d for d in state.get("devices", []) if any(f.get("severity") == "warn" for f in d.get("flags", []))]
    if flagged:
        names = ", ".join((d.get("name") or d.get("host") or d.get("ip")) for d in flagged[:4])
        add("devices", "low", f"{len(flagged)} enhed(er) med åbne, usikre porte",
            f"Disse enheder svarer på usikre tjenester: {names}.",
            ["Slå Telnet/FTP fra i enhedens indstillinger, eller opdatér dens software.",
             "Kender du ikke enheden, så fjern den fra netværket og skift Wi-Fi-kodeord."])
    if state.get("rooms") and not aps:
        add("noaps", "low", "Marker hvor hovedpunkt, kablede AP'er og mesh-punkter står",
            "Uden placering af punkterne kan anbefalingerne ikke pege på det rigtige punkt.",
            ["Åbn Rum, vælg rummet og tryk 'Hovedpunkt står her', 'Kablet AP står her' eller 'Mesh-punkt står her'."])
    unmeasured = [r["name"] for r in state.get("rooms", []) if r["id"] not in latest]
    if unmeasured and len(latest) >= 1:
        add("unmeasured", "low", f"{len(unmeasured)} rum er ikke målt",
            "Jo flere rum du måler, jo sikrere bliver konklusionen. Ikke målt: " + ", ".join(unmeasured[:5]) + ".",
            ["Gå rundt og mål de resterende rum."])

    if not any(f["severity"] in ("high", "med") for f in findings):
        add("all_good", "ok", "Ingen tydelige fejl i det du har målt",
            "Signal, hastighed og svartid ser fornuftige ud i de målte rum.",
            ["Oplever du problemer på bestemte tidspunkter, så mål igen dér og på det tidspunkt."])

    findings.sort(key=lambda f: SEV_ORDER[f["severity"]])
    highs = sum(f["severity"] == "high" for f in findings)
    meds = sum(f["severity"] == "med" for f in findings)
    if highs:
        overall = {"level": "bad", "title": "Der er fundet fejl",
                   "text": f"{highs} alvorlig(e) og {meds} mindre punkt(er). Start øverst."}
    elif meds:
        overall = {"level": "mid", "title": "Kan forbedres",
                   "text": f"{meds} punkt(er) kan gøre Wi-Fi'et bedre."}
    else:
        overall = {"level": "good", "title": "Ser godt ud", "text": "Ingen tydelige fejl i de målte rum."}
    return {"overall": overall, "findings": findings, "room_status": room_status}
