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


def _L(lang):
    """Vælger dansk eller engelsk tekst: L(dansk, engelsk)."""
    return (lambda da, en: en) if lang == "en" else (lambda da, en: da)


def classify(m, sub_down=None, lang="da"):
    """God / Middel / Dårlig for én måling, med begrundelser."""
    L = _L(lang)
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
            bad.append(L("Svagt signal", "Weak signal"))
        elif rssi < -62:
            mid.append(L("Middel signal", "Medium signal"))
    if down is not None:
        if down < speed_bad:
            bad.append(L("Meget lav hastighed", "Very low speed"))
        elif down < speed_ok:
            mid.append(L("Hastigheden er under det forventede", "Speed is below what is expected"))
    if loss >= 5:
        bad.append(L("Pakketab", "Packet loss"))
    elif loss >= 1:
        mid.append(L("Lidt pakketab", "Some packet loss"))
    if lat is not None:
        if lat >= 100:
            bad.append(L("Høj svartid", "High latency"))
        elif lat >= 40:
            mid.append(L("Svartid lidt høj", "Latency slightly high"))
    if bad:
        return {"level": "bad", "reasons": bad + mid}
    if mid:
        return {"level": "mid", "reasons": mid}
    return {"level": "good", "reasons": []}


def _rooms(state):
    return {r["id"]: r for r in state.get("rooms", [])}


def _name(rooms, rid, lang="da"):
    return rooms.get(rid, {}).get("name", "the room" if lang == "en" else "rummet")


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


def diagnose(state, lang="da"):
    L = _L(lang)
    settings = state.get("settings", {})
    sub = settings.get("down") or None
    rooms = _rooms(state)
    aps = state.get("aps", [])
    latest = latest_by_room(state.get("measurements", []) + plan_room_measurements(state))
    findings = []

    def add(fid, sev, title, why, action, room_ids=None):
        findings.append({"id": fid, "severity": sev, "title": title, "why": why,
                         "action": action, "rooms": room_ids or []})

    room_status = {rid: {**classify(m, sub, lang), "m": m} for rid, m in latest.items()}

    if not latest:
        add("start", "low", L("Mål først et par rum", "Measure a few rooms first"),
            L("Der er ingen målinger endnu, så der er intet at drage konklusioner af.",
              "There are no measurements yet, so there is nothing to draw conclusions from."),
            [L("Gå til Hus, vælg et rum og tryk Mål her.", "Go to House, choose a room and press Measure here."),
             L("Start gerne i rummet hvor hovedpunktet står, og gå derefter videre til rummene med problemer.",
               "Preferably start in the room where the main point is, then move on to the rooms with problems.")])
        return {"overall": {"level": "mid", "title": L("Ikke målt endnu", "Not measured yet"),
                            "text": L("Mål mindst to rum for at få en vurdering.", "Measure at least two rooms to get an assessment.")},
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
                title = L("{r}: fuldt signal, men kun {d} Mbit", "{r}: full signal, but only {d} Mbit").format(r=_name(rooms, rid, lang), d=_fmt(m["down"]))
                if wnodes and not nodes:
                    add("wiredslow_" + rid, "high", title,
                        L("Signalet fra det kablede AP ({ap}) er stærkt ({s} dBm), men hastigheden er langt under det bedste rum ({b} Mbit). "
                          "Når AP'et sidder på kabel, ligger problemet typisk i kablet, switch-porten eller AP'ets kanalbredde, ikke i Wi-Fi-signalet.",
                          "The signal from the wired AP ({ap}) is strong ({s} dBm), but the speed is far below the best room ({b} Mbit). "
                          "When the AP is on a cable, the problem is usually the cable, the switch port or the AP's channel width, not the Wi-Fi signal.")
                        .format(ap=wnodes[0]["name"], s=_fmt(m["rssi"]), b=_fmt(best)),
                        [L("Tjek at kablet er Cat5e/Cat6 og uden knæk, og at porten kører 1 Gbit (ikke 100 Mbit).",
                           "Check that the cable is Cat5e/Cat6 without kinks, and that the port runs at 1 Gbit (not 100 Mbit)."),
                         L("Prøv en anden port eller et andet kabel, og tjek PoE-budgettet på switchen.",
                           "Try another port or cable, and check the PoE budget on the switch."),
                         L("Tjek at AP'et ikke deler kanal med nabo-AP'et. Se Kanaloversigten.",
                           "Check that the AP does not share a channel with the neighbouring AP. See the channel overview.")],
                        [rid])
                    continue
                who = (L("mesh-punktet ({n})", "the mesh point ({n})").format(n=nodes[0]["name"]) if nodes
                       else L("punktet der dækker rummet", "the point covering the room"))
                add("backhaul_" + rid, "high", title,
                    L("Signalet fra {w} er stærkt ({s} dBm), så problemet ligger ikke mellem din enhed og punktet. Det bedste rum når {b} Mbit. "
                      "Forskellen passer med et svagt link tilbage til hovedpunktet, hvor punktet selv kun får en brøkdel af hastigheden.",
                      "The signal from {w} is strong ({s} dBm), so the problem is not between your device and the point. The best room reaches {b} Mbit. "
                      "The difference fits a weak link back to the main point, where the point itself only gets a fraction of the speed.")
                    .format(w=who, s=_fmt(m["rssi"]), b=_fmt(best)),
                    [L("Flyt mesh-punktet tættere på hovedpunktet. Et godt sted har -60 dBm eller bedre fra hovedpunktet. Brug Flyt-guiden og se tallet live.",
                       "Move the mesh point closer to the main point. A good spot has -60 dBm or better from the main point. Use the Move guide and watch the number live."),
                     L("Kan hovedpunktet flyttes mere centralt, fx i kælderen på kabel, hjælper det ofte mere end ekstra punkter.",
                       "If the main point can be moved more centrally, e.g. in the basement on a cable, it often helps more than extra points."),
                     L("Kan du trække netværkskabel til mesh-punktet, forsvinder problemet helt.",
                       "If you can run a network cable to the mesh point, the problem goes away completely."),
                     L("Tjek at punktet ikke står bag metal, i skab eller bag et spejl.",
                       "Check that the point is not behind metal, in a cupboard or behind a mirror.")],
                    [rid])

    # 2) Dækningshul
    for rid, m in latest.items():
        if rid in backhaul or m.get("rssi") is None or m["rssi"] >= -70:
            continue
        sev = "high" if m["rssi"] < -75 else "med"
        add("coverage_" + rid, sev,
            L("{r}: svag dækning ({s} dBm)", "{r}: weak coverage ({s} dBm)").format(r=_name(rooms, rid, lang), s=_fmt(m["rssi"])),
            L("Signalet er for svagt til stabil hastighed. Væg, etageadskillelse eller afstand dæmper det.",
              "The signal is too weak for stable speed. Walls, floors or distance attenuate it."),
            [L("Placér et mesh-punkt mellem hovedpunktet og rummet, dér hvor det stadig får -60 dBm eller bedre fra hovedpunktet. Ikke inde i rummet med dårligt signal.",
               "Place a mesh point between the main point and the room, where it still gets -60 dBm or better from the main point. Not inside the room with poor signal."),
             L("Er der kælder, stue og 1. sal, giver ét punkt per etage tæt på trappen ofte bedst dækning.",
               "With a basement, ground floor and 1st floor, one point per floor near the stairs often gives the best coverage."),
             L("Sidder hovedpunktet lavt eller i et hjørne, så prøv en mere central og højere placering.",
               "If the main point is low or in a corner, try a more central and higher position.")],
            [rid])

    # 3) Stærkt signal men 2,4 GHz
    for rid, m in latest.items():
        if m.get("band") == "2.4" and m.get("rssi") is not None and m["rssi"] >= -65 \
                and m.get("down") is not None and m["down"] < (0.4 * sub if sub else 80):
            add("band24_" + rid, "med", L("{r}: din enhed sidder på 2,4 GHz", "{r}: your device is on 2.4 GHz").format(r=_name(rooms, rid, lang)),
                L("2,4 GHz er langsommere og mere belastet end 5 GHz, selv med stærkt signal.",
                  "2.4 GHz is slower and more congested than 5 GHz, even with a strong signal."),
                [L("Giv 5 GHz-nettet et eget navn i routeren og forbind enheden til det.",
                   "Give the 5 GHz network its own name in the router and connect the device to it."),
                 L("Slå 'band steering' til, hvis dit udstyr har det.", "Turn on 'band steering' if your equipment has it.")], [rid])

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
            add("channel", "med", L("{n} nabonetværk deler kanal {c}", "{n} neighbouring networks share channel {c}").format(n=len(near), c=own_ch),
                L("Flere stærke netværk på samme kanal skal dele sendetiden, og det giver svingende hastighed.",
                  "Several strong networks on the same channel have to share airtime, which gives fluctuating speed."),
                [L("Skift kanal i routeren eller mesh-appen. På 2,4 GHz bruges kun 1, 6 eller 11.",
                   "Change channel in the router or mesh app. On 2.4 GHz use only 1, 6 or 11."),
                 L("På 5 GHz er 36, 40, 44 og 48 ofte mindst belastet.", "On 5 GHz, 36, 40, 44 and 48 are often the least congested.")])

    # 5) Svartid og pakketab
    shaky = [rid for rid, m in latest.items()
             if m.get("rssi") is not None and m["rssi"] >= -65
             and ((m.get("lat_gw") or 0) >= 20 or (m.get("loss") or 0) >= 2)]
    if shaky:
        add("noise", "med", L("Uro på Wi-Fi'et trods fint signal", "Unstable Wi-Fi despite a good signal"),
            L("Høj svartid til routeren eller pakketab ved godt signal tyder på interferens eller overbelastning.",
              "High latency to the router or packet loss with a good signal suggests interference or congestion."),
            [L("Skift kanal. Flyt punktet væk fra mikroovn, DECT-telefon og store metalflader.",
               "Change channel. Move the point away from microwave ovens, DECT phones and large metal surfaces."),
             L("Tjek om en enhed trækker meget (backup, streaming) mens du måler.",
               "Check whether a device is using a lot (backup, streaming) while you measure.")], shaky)
    slow_line = [rid for rid, m in latest.items()
                 if (m.get("lat_gw") is not None and m["lat_gw"] < 10) and (m.get("lat_net") or 0) >= 60]
    if slow_line:
        add("line", "med", L("Høj svartid til internettet selv tæt på routeren", "High latency to the internet even close to the router"),
            L("Routeren svarer hurtigt, men turen ud på internettet er langsom. Det peger på linjen eller udbyderen.",
              "The router responds quickly, but the trip out to the internet is slow. That points to the line or the provider."),
            [L("Genstart modem og router og mål igen.", "Restart the modem and router and measure again."),
             L("Mål med kabel direkte i routeren for at udelukke Wi-Fi.", "Measure with a cable directly in the router to rule out Wi-Fi."),
             L("Kontakt udbyderen, hvis det fortsætter.", "Contact the provider if it continues.")], slow_line)

    # 6) Internetforbindelsen (den hastighed, kunden betaler for)
    if sub and best is not None and best < 0.5 * sub:
        pct = round(100 * best / sub)
        add("subscription", "high" if pct < 30 else "med",
            L("Selv det bedste rum når kun {p} % af internethastigheden", "Even the best room only reaches {p} % of the internet speed").format(p=pct),
            L("Højeste måling er {b} Mbit, men internetforbindelsen er på {s} Mbit. Det er ikke kun et placeringsproblem.",
              "The highest measurement is {b} Mbit, but the internet connection is {s} Mbit. It is not only a placement problem.").format(b=_fmt(best), s=_fmt(sub)),
            [L("Mål med kabel direkte i routeren. Er hastigheden også lav dér, ligger fejlen i linje eller router.",
               "Measure with a cable directly in the router. If the speed is also low there, the fault is in the line or router."),
             L("Er routeren fra udbyderen gammel, så bed om en nyere (Wi-Fi 6 eller nyere).",
               "If the provider's router is old, ask for a newer one (Wi-Fi 6 or newer)."),
             L("Tjek om mesh-systemet har en 100 Mbit-port, der bremser.", "Check whether the mesh system has a 100 Mbit port that slows it down.")])

    # 7) Enheder
    flagged = [d for d in state.get("devices", []) if any(f.get("severity") == "warn" for f in d.get("flags", []))]
    if flagged:
        def _nm(d):
            n = d.get("name") or d.get("host") or d.get("ip")
            return L("Ukendt enhed", "Unknown device") if n == "Ukendt enhed" else n
        names = ", ".join(_nm(d) for d in flagged[:4])
        add("devices", "low", L("{n} enhed(er) med åbne, usikre porte", "{n} device(s) with open, insecure ports").format(n=len(flagged)),
            L("Disse enheder svarer på usikre tjenester: {x}.", "These devices respond on insecure services: {x}.").format(x=names),
            [L("Slå Telnet/FTP fra i enhedens indstillinger, eller opdatér dens software.",
               "Turn off Telnet/FTP in the device's settings, or update its software."),
             L("Kender du ikke enheden, så fjern den fra netværket og skift Wi-Fi-kodeord.",
               "If you do not recognise the device, remove it from the network and change the Wi-Fi password.")])
    if state.get("rooms") and not aps:
        add("noaps", "low", L("Marker hvor hovedpunkt, kablede AP'er og mesh-punkter står", "Mark where the main point, wired APs and mesh points are"),
            L("Uden placering af punkterne kan anbefalingerne ikke pege på det rigtige punkt.",
              "Without the points' positions, the recommendations cannot point to the right point."),
            [L("Åbn Rum, vælg rummet og tryk 'Hovedpunkt står her', 'Kablet AP står her' eller 'Mesh-punkt står her'.",
               "Open Rooms, choose the room and press 'Main point is here', 'Wired AP is here' or 'Mesh point is here'.")])
    unmeasured = [r["name"] for r in state.get("rooms", []) if r["id"] not in latest]
    if unmeasured and len(latest) >= 1:
        add("unmeasured", "low", L("{n} rum er ikke målt", "{n} rooms are not measured").format(n=len(unmeasured)),
            L("Jo flere rum du måler, jo sikrere bliver konklusionen. Ikke målt: ", "The more rooms you measure, the more reliable the conclusion. Not measured: ")
            + ", ".join(unmeasured[:5]) + ".",
            [L("Gå rundt og mål de resterende rum.", "Walk around and measure the remaining rooms.")])

    if not any(f["severity"] in ("high", "med") for f in findings):
        add("all_good", "ok", L("Ingen tydelige fejl i det du har målt", "No clear faults in what you have measured"),
            L("Signal, hastighed og svartid ser fornuftige ud i de målte rum.", "Signal, speed and latency look reasonable in the measured rooms."),
            [L("Oplever du problemer på bestemte tidspunkter, så mål igen dér og på det tidspunkt.",
               "If you have problems at certain times, measure again there and at that time.")])

    findings.sort(key=lambda f: SEV_ORDER[f["severity"]])
    highs = sum(f["severity"] == "high" for f in findings)
    meds = sum(f["severity"] == "med" for f in findings)
    if highs:
        overall = {"level": "bad", "title": L("Der er fundet fejl", "Problems were found"),
                   "text": L("{h} alvorlig(e) og {m} mindre punkt(er). Start øverst.", "{h} serious and {m} minor issue(s). Start at the top.").format(h=highs, m=meds)}
    elif meds:
        overall = {"level": "mid", "title": L("Kan forbedres", "Can be improved"),
                   "text": L("{m} punkt(er) kan gøre Wi-Fi'et bedre.", "{m} issue(s) can make the Wi-Fi better.").format(m=meds)}
    else:
        overall = {"level": "good", "title": L("Ser godt ud", "Looks good"), "text": L("Ingen tydelige fejl i de målte rum.", "No clear faults in the measured rooms.")}
    return {"overall": overall, "findings": findings, "room_status": room_status}
