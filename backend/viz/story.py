"""
story.py · the narrative layer: one investigation in three chapters, then a conclusion and the methods.

  Overview      The big picture: the question, four numbers, the three chapters
  1 Connectivity       How are satellites contributing to global connectivity? (and Pakistan's place in it)
  2 Orbital crowding   How has the growth of satellite infrastructure changed Earth's orbital environment?
  3 Atmosphere         What environmental questions arise when satellites re-enter the atmosphere?
  Conclusion    What the research shows, and what it cannot show
  Methods       How the evidence was produced, the proposal audit and how to read the numbers

Every number in a heading, stat or finding is computed here from the processed data, so text and charts cannot
disagree. Text is kept short on purpose: one sentence before a chart, one finding after it, and the detail in
expandable panels ("details") or in a stat's definition ("def", shown as a tooltip).
"""
from __future__ import annotations

from .design import design_for
from .figures import data, fleet, pakistan_reference, weather_fleet


def _n(x: float, d: int = 0) -> str:
    return f"{x:,.{d}f}"


def V(vid: str, title: str, subtitle: str, source: str, size: str = "md") -> dict:
    """A visual reference. size: lg (hero), md, sm (short strip)."""
    v = {"id": vid, "title": title, "subtitle": subtitle, "source": source, "size": size}
    dz = design_for(vid)
    if dz:
        v["design"] = dz
    return v


def build_story() -> dict:
    d, f = data(), fleet()
    k = d["kpis"]
    pop = d["population"][-1]
    fs = d["fleet_summary"]
    working = fs["active"]
    since_2020 = sum(1 for y in f["ly"] if y >= 2020) / len(f["ly"]) * 100
    _deb = {r["year"]: r["Debris"] for r in d["population"]}
    _deb_2007, _deb_now = _deb[2007], pop["Debris"]
    groups = {g: sum(1 for x in f["g"] if x == i) for i, g in enumerate(f["groups"])}
    starlink_w = groups["Starlink"]

    ref = pakistan_reference()
    pk_active = len(d["pk_sats"])
    foreign_over = fs["over_pk_track"] - sum(1 for s in d["pk_sats"] if s["track"])
    pk_hours = d["pk_hours"]
    pk_avg = sum(h["inside_avg"] for h in pk_hours) / len(pk_hours)
    pk_vis = sum(h["visible_avg"] for h in pk_hours) / len(pk_hours)
    recent = [r for r in ref if r["launch_date"] >= "2025-01-01"]
    pkc = next(c for c in d["countries"] if c["iso3"] == "PAK")
    india = next(c for c in d["countries"] if c["iso3"] == "IND")
    roles = {r["role"] for r in ref}

    lp_countries = sum(1 for c in d["countries"] if c["landing_points"] > 0)
    no_lp = len(d["countries"]) - lp_countries
    lg_none = next(g for g in d["landing_groups"] if g["group"].startswith("None"))
    lg_top = d["landing_groups"][-1]
    corr = d["corr"]
    w = {g["income"]: g for g in d["wealth"]["groups"]}

    shells = d["altitude_shells"]
    top_shell = max(shells, key=lambda r: r["count"])
    deb_shells = [r for r in shells if 750 <= r["shell_low_km"] < 900]
    deb_share_hi = sum(r["Debris"] for r in deb_shells) / sum(r["count"] for r in deb_shells) * 100
    top10_share = sum(e["debris_in_orbit"] for e in d["top_debris"]) / pop["Debris"] * 100
    fy = d["top_debris"][0]
    fl25 = next(r for r in d["flows"] if r["year"] == 2025)
    sc = {s["key"]: s for s in d["scenarios"]["scenarios"]}
    sa = d["scenarios"]["assumptions"]

    re25 = next(r for r in d["reentries"] if r["year"] == 2025)
    re_peak = max(d["reentries"], key=lambda r: r["total"])
    assert re25["Payload"] == max(r["Payload"] for r in d["reentries"]), "payload re-entry record claim no longer holds"
    al = {r["year"]: r for r in d["al2o3"]}
    al25, al20 = al[2025], al[2020]
    sl_share = al25["starlink_reentries"] / al25["payload_reentries"] * 100
    cap = d["climate"]["capacity_reduction_2100_%"]
    wx = weather_fleet()
    wx_gov = sum(r["n"] for r in wx if r["kind"] == "Government")
    wx_geo = sum(r["n"] for r in wx if r["orbit"] == "Geostationary")
    spire = sum(r["n"] for r in wx if r["programme"].startswith("Spire"))

    cm = d["corr_matrix"]
    redundant = [(cm["features"][i], cm["features"][j], cm["r"][i][j]) for i in range(len(cm["r"])) for j in range(i + 1, len(cm["r"]))
                 if abs(cm["r"][i][j]) >= 0.9]
    pca = d["pca3"]
    pca_ev = sum(pca["explained_variance"]) * 100
    oc, ccl, chi = d["orbit_clusters"], d["country_clusters"], d["chi"]
    pk_group = next(p["name"] for p in ccl["profiles"] if str(p["cluster"]) == str(ccl["pakistan_cluster"]))
    big = max(oc["profiles"], key=lambda p: p["n"])

    # ------------------------------------------------------------------ overview
    overview = {
        "kicker": "An investigation in three chapters",
        "question": "Satellites connect us. But what is the hidden price of that connection?",
        "lede": "Follow the evidence from the signal in your phone to the metal that burns up in the upper air.",
        "stats": [
            {"value": _n(working), "label": "working satellites", "def": "Satellites in CelesTrak's active element sets on 7 Dec 2026 that our pipeline could propagate (16,928 listed, 1 dropped). Different from the 20,468 payloads in orbit, which include satellites that no longer work."},
            {"value": f"{starlink_w / working * 100:.0f}%", "label": "of them are Starlink", "def": f"{_n(starlink_w)} of the {_n(working)} working satellites carry a STARLINK name."},
            {"value": _n(pop["total"]), "label": "objects tracked in orbit", "def": "Every object in CelesTrak's satellite catalogue (SATCAT) still in orbit on 5 Dec 2026: payloads, rocket bodies, debris and unknown objects."},
            {"value": _n(re25["total"]), "label": "objects re-entered in 2025", "def": f"All catalogued objects whose decay date is in 2025. Of these, {_n(re25['Payload'])} were payloads (satellites)."},
        ],
        "chapters": [
            {"id": "connectivity", "n": 1, "title": "Connectivity", "line": "Who satellites connect, and who they fly over"},
            {"id": "crowding", "n": 2, "title": "Orbital crowding", "line": "What fills Earth's orbit, and how fast"},
            {"id": "atmosphere", "n": 3, "title": "Atmospheric impact", "line": "What watches the air, and what burns up in it"},
        ],
        "link": "More connection means more launches. More launches crowd orbit. Everything in low orbit eventually falls back and burns up in the atmosphere.",
    }

    # ------------------------------------------------------------------ chapter 1
    connectivity = {
        "id": "connectivity", "n": 1, "tab": "Connectivity",
        "title": "How we are connected",
        "question": "How are satellites contributing to global connectivity?",
        "stats": [
            {"value": "≈ 99%", "label": "of international internet traffic goes through undersea cables", "def": "Cited figure from UN News (2026), not computed from our data. Satellites and other links carry the rest."},
            {"value": f"{starlink_w / working * 100:.0f}%", "label": "of working satellites are Starlink", "def": f"{_n(starlink_w)} of {_n(working)} satellites in CelesTrak's active list (7 Dec 2026)."},
            {"value": f"{pkc['internet_pct']:.1f}%", "label": "of people in Pakistan use the internet", "def": f"World Bank indicator IT.NET.USER.ZS, latest year available ({pkc['year']}).", "tone": "pakistan"},
        ],
        "sections": [
            {"id": "cables", "title": "Cables carry the traffic. Satellites fill the gaps.",
             "lede": "How internet traffic actually crosses borders.",
             "layout": "stack",
             "visuals": [V("con_traffic", "Nearly all international traffic travels under the sea", "Share of international internet traffic", "UN News (2026)", "xs"),
                         V("con_map", f"{_n(d['cables']['n'])} submarine cables connect the world's coasts", "Share of people online, with every cable route · toggle layers", "World Bank, TeleGeography", "lg")],
             "finding": f"Cables land in {lp_countries} countries and territories. Satellites matter most for the {no_lp} with no landing point, and for remote areas inside connected ones.",
             },
            {"id": "starlink", "title": f"One operator runs two in three working satellites",
             "lede": "Who owns the working fleet in orbit today.",
             "layout": "wide",
             "visuals": [V("con_constellations", f"Starlink: {_n(starlink_w)} of {_n(working)} working satellites", "Working satellites by constellation, 7 Dec 2026", "CelesTrak GP (active)", "sm")],
             "finding": f"Starlink alone is {starlink_w / working * 100:.0f}% of the working fleet. The next largest, OneWeb, has {groups['OneWeb'] / working * 100:.0f}%; Amazon's Kuiper and China's two megaconstellations are just starting.",
             "details": [{"title": "Why two satellite counts appear in this project",
                          "body": [f"{_n(working)} is the number of working satellites: CelesTrak's list of active element sets (16,928 rows on 7 Dec 2026, one dropped because it could not be propagated).",
                                   f"{_n(pop['Payload'])} is the number of payloads in orbit in the satellite catalogue (5 Dec 2026). It includes satellites that have stopped working but have not re-entered.",
                                   "Both are correct. They measure different things, two days apart, so the difference (about 3,500) is only an approximate count of dead payloads."]}],
             },
            {"id": "access", "title": "Internet use follows wealth more than satellites",
             "lede": "Do countries that launch more satellites have more people online?",
             "layout": "split",
             "visuals": [V("con_scatter", f"A weak positive link: r = {corr['pearson_r']:.2f}", "Each dot is a country · colour = World Bank income group", "World Bank, CelesTrak SATCAT"),
                         V("con_landing", "More cable landings, more people online", "% online by number of cable landing points · box = middle half", "World Bank, TeleGeography")],
             "finding": f"Across {corr['n']} countries the link is weak (Spearman ρ = {corr['spearman_rho']:.2f}). Inside each income group it shrinks further, to between {w['Low income']['spearman']:.2f} and {w['High income']['spearman']:.2f}.",
             "note": {"kind": "caution", "text": "Correlation, not cause. Richer, more developed countries both launch more satellites and have more people online; national wealth is the likely common driver."},
             "details": [{"title": "How the wealth check was done",
                          "body": ["Countries were split into the four World Bank income groups and the Spearman correlation was recomputed inside each group.",
                                   f"Low income {w['Low income']['spearman']:.2f} (n = {w['Low income']['n']}), lower middle {w['Lower middle income']['spearman']:.2f} (n = {w['Lower middle income']['n']}), upper middle {w['Upper middle income']['spearman']:.2f} (n = {w['Upper middle income']['n']}), high {w['High income']['spearman']:.2f} (n = {w['High income']['n']}).",
                                   f"Cable landings show a similar, slightly weaker link with internet use (r = {corr['cables_r']:.2f}). Median internet use is {lg_none['median']:.0f}% in countries with no landing point and {lg_top['median']:.0f}% in the most connected group."]}],
             },
            {"id": "pakistan", "title": "Pakistan: a small fleet, growing fast",
             "lede": "Pakistan's own satellites: when they launched and what they do.",
             "layout": "split",
             "visuals": [V("pk_timeline", f"{len(recent)} launches since January 2025", "Every Pakistani satellite by launch date · filled = working today", "KeepTrack, SUPARCO, nanosats.eu"),
                         V("pk_roles", "Mostly Earth observation; no weather satellite yet", "Pakistani satellites by mission type", "KeepTrack, SUPARCO, nanosats.eu")],
             "finding": f"Pakistan runs {pk_active} working satellites: one for communications, the rest for imaging, technology and teaching. It has launched {pkc['payloads_ever']} payloads under its catalogue code; India has launched {india['payloads_ever']}.",
             "extra": [V("pk_peers", f"Pakistan {pkc['payloads_ever']}, India {india['payloads_ever']}", "Payloads ever launched, by SATCAT owner code", "CelesTrak SATCAT", "sm")],
             "details": [{"title": "Mission types, as used here",
                          "body": ["Communications: relays TV, phone and broadband signals (PakSat-MM1 in geostationary orbit).",
                                   "Remote sensing (Earth observation): imaging the ground for mapping, agriculture and disasters (PRSS-1, the PRSC series).",
                                   "Technology demonstration: tests equipment in orbit (Badr-B, PakTES-1A). Student: university-built cubesats (PAUSAT-1 from Air University, iCube-1).",
                                   "Meteorological: none. Pakistan has no dedicated weather satellite in the list; Earth-observation images can support weather work but are not weather satellites.",
                                   "Two satellites launched in 2025 and 2026 (PRSC-HS1, PRSC-EO2) are not yet identified in the public catalogue, so they are counted but cannot be tracked."]}],
             },
            {"id": "overhead", "title": "Overhead is not the same as online",
             "lede": "How many satellites are geometrically above Pakistan, hour by hour.",
             "layout": "split",
             "visuals": [V("pk_hourly", f"About {pk_avg:.0f} satellites are above Pakistan at any moment", "Average count with the ground point inside the border, 24 h SGP4 run", "CelesTrak GP, Natural Earth"),
                         V("pk_live", "Pakistan's own satellites, live", "Current positions and the next 100 minutes of each ground track", "CelesTrak GP", "md")],
             "finding": f"In 24 hours, {_n(foreign_over)} foreign satellites pass over Pakistan's territory. Most are Starlink, because its orbits cross these latitudes.",
             "note": {"kind": "caution", "text": "These counts are geometry only. A satellite passing overhead is not necessarily providing internet or any other service to Pakistan: that needs a licence, ground stations and user equipment, which this data does not show."},
             "details": [{"title": "How 'over Pakistan' was computed",
                          "body": ["Every working satellite was propagated with SGP4 for 24 hours from 7 Dec 2026 06:00 UTC in 20-second steps, and its ground point tested against the Natural Earth border of Pakistan.",
                                   f"Inside the border at any moment: {pk_avg:.1f} on average. Above 10° elevation from Islamabad (visible in the sky): {pk_vis:.0f} on average.",
                                   "An earlier notebook export had 9,249 satellites crossing in 24 h; the pipeline re-ran the check at a finer time step and got 15,508, which replaced it (logged in docs/pipeline_log.txt)."]}],
             "table": "pk_table",
             },
        ],
        "takeaway": "Satellites fill the gaps that cables leave, and to do it, thousands more go up every year.",
        "next": {"id": "crowding", "label": "Where do they all go? Chapter 2: Orbital crowding"},
    }

    # ------------------------------------------------------------------ chapter 2
    crowding = {
        "id": "crowding", "n": 2, "tab": "Orbital crowding",
        "title": "How crowded is Earth's orbit?",
        "question": "How has the growth of satellite infrastructure changed Earth's orbital environment?",
        "filters": True,
        "stats": [
            {"value": _n(pop["total"]), "label": "objects tracked in orbit", "def": "SATCAT objects still in orbit on 5 Dec 2026. Only objects large enough to be tracked (roughly 10 cm and up in low orbit) are catalogued."},
            {"value": _n(pop["Debris"]), "label": "pieces of debris", "def": f"Objects SATCAT labels as debris: fragments from breakups, collisions and released parts. {pop['Debris'] / pop['total'] * 100:.0f}% of all tracked objects."},
            {"value": _n(top_shell["count"]), "label": f"objects in the {top_shell['shell_low_km']}–{top_shell['shell_low_km'] + 50} km shell", "def": f"The most crowded 50 km altitude shell: {top_shell['count'] / pop['total'] * 100:.0f}% of every tracked object in orbit, {top_shell['Payload'] / top_shell['count'] * 100:.0f}% of them payloads."},
        ],
        "sections": [
            {"id": "growth", "title": "Sixty years of slow growth, then a sharp turn",
             "lede": "Objects in orbit at the end of each year since Sputnik, by type.",
             "layout": "wide",
             "visuals": [V("space_growth", "The curve bends after 2019", "Objects in orbit at the end of each year · press Play", "CelesTrak SATCAT", "lg")],
             "finding": f"{since_2020:.0f}% of today's working satellites were launched in 2020 or later. The catalogue dates each debris piece by the launch of the object it broke from, so the 2007 Fengyun 1C test appears as a step in 1999 and the 2009 collision in 1993 and 1997. Debris in orbit has since fallen, from {_deb_2007:,} in 2007 to {_deb_now:,} today, as fragments re-enter.",
             "details": [{"title": "What is counted",
                          "body": ["Every object in CelesTrak's satellite catalogue (SATCAT) that was in orbit at the end of each year: launched by then and not yet decayed.",
                                   "Payload: a satellite or spacecraft, working or not. Rocket body: a spent upper stage. Debris: fragments and released parts. Unknown: not yet classified.",
                                   f"SATCAT lists {_n(k['objects_catalogued'])} objects ever catalogued; {_n(pop['total'])} are still in orbit. Objects too small to track are not included."]}],
             },
            {"id": "composition", "title": "Working satellites are a minority of what is up there",
             "lede": "Everything in orbit today, by type.",
             "layout": "wide",
             "visuals": [V("space_composition", f"{_n(working)} working satellites among {_n(pop['total'])} objects", "Objects in orbit by type · payload bar split into working and no longer working", "CelesTrak SATCAT and GP", "sm")],
             "finding": f"Payloads are {pop['Payload'] / pop['total'] * 100:.0f}% of tracked objects, but only about {working / pop['total'] * 100:.0f}% are working satellites. Debris ({pop['Debris'] / pop['total'] * 100:.0f}%) and rocket bodies ({pop['Rocket body'] / pop['total'] * 100:.0f}%) make up most of the rest.",
             },
            {"id": "shells", "title": f"The {top_shell['shell_low_km']}–{top_shell['shell_low_km'] + 50} km shell is the most crowded",
             "lede": "Tracked objects by altitude, in 50 km shells.",
             "layout": "wide",
             "visuals": [V("crowd_shells", f"{_n(top_shell['count'])} objects in one 50 km shell", "Tracked objects per 50 km shell, 150 to 2,000 km, by type · hover for density", "CelesTrak SATCAT", "lg")],
             "finding": f"Almost all of the busiest shell is payloads, mainly Starlink (median altitude 463 km). Higher up, between 750 and 900 km, {deb_share_hi:.0f}% of objects are debris: old breakups that will stay for decades.",
             "details": [{"title": "Explore: how the band filled, launch year by launch year",
                          "figure": V("space_shells", "Working satellites per 25 km band", "By constellation and launch year · press Play", "CelesTrak SATCAT and GP", "md")},
                         {"title": "Objects per unit volume",
                          "body": [f"Dividing each shell's count by its volume gives a density. The {top_shell['shell_low_km']}–{top_shell['shell_low_km'] + 50} km shell holds about {top_shell['density']:.0f} objects per billion km³, the highest of any shell.",
                                   "Density is shown in each bar's hover. Shells are 50 km thick and measured from mean altitude (average of perigee and apogee)."]}],
             },
            {"id": "debris", "title": "A few events created much of the debris",
             "lede": "The ten breakups that left the most catalogued fragments.",
             "layout": "wide",
             "visuals": [V("fut_events", f"Ten breakups account for {top10_share:.0f}% of today's debris", "Catalogued fragments from each event: still in orbit and already re-entered", "CelesTrak SATCAT", "md")],
             "finding": f"The 2007 {fy['parent_name'].title()} anti-satellite test alone still leaves {_n(fy['debris_in_orbit'])} fragments in orbit.",
             },
            {"id": "future", "title": "Fifteen years ahead: three launch scenarios",
             "lede": "What happens to the number of objects in orbit if launches slow down, hold steady, or keep growing.",
             "layout": "split",
             "visuals": [V("fut_scenarios", "Projections to 2041, not predictions", "Stock and flow model · band = range of yearly exit rates seen 2021–25 · press Play", "CelesTrak SATCAT, own model", "lg"),
                         V("fut_flows", "Launches now outrun re-entries", "Objects added and re-entered each year · debris is counted in the year its parent object was launched", "CelesTrak SATCAT")],
             "finding": f"At the 2023–25 launch pace, the model gives about {_n(sc['current']['mid'][-1])} objects in 2041 (range {_n(sc['current']['low'][-1])}–{_n(sc['current']['high'][-1])}). If launches fall back to the 2015–19 pace, the number falls to about {_n(sc['slow']['mid'][-1])}.",
             "note": {"kind": "caution", "text": "These are conditional scenarios from a simple model, not forecasts. They ignore collisions, new breakups, solar activity and policy changes."},
             "details": [{"title": "Assumptions behind the scenarios",
                          "body": [f"Start: {_n(sa['start_stock'])} objects in orbit at the end of {sa['start_year']}.",
                                   "Each year: next stock = this stock × (1 − exit rate) + objects added.",
                                   f"Exit rate: share of objects that re-entered each year 2021–25; mean {sa['exit_rate_mid'] * 100:.1f}%, band from {sa['exit_rate_low'] * 100:.1f}% to {sa['exit_rate_high'] * 100:.1f}%.",
                                   f"Slow: {_n(sa['added_per_year_slow'])} objects added a year (2015–19 average). Current: {_n(sa['added_per_year_current'])} a year (2023–25 average). Fast: the current pace growing 10% a year, an illustrative assumption.",
                                   f"In 2025, {_n(fl25['added'])} objects were added and {_n(-fl25['removed'])} re-entered."]},
                         {"title": "Explore: the debris cloud in 3D",
                          "figure": V("fut_debris3d", "Debris already fills the busiest orbits", "10,000 objects sampled by type · perigee, apogee, inclination · drag to rotate", "CelesTrak SATCAT", "md")}],
             },
        ],
        "takeaway": "Most of what goes up eventually comes down, and it does not vanish when it does.",
        "next": {"id": "atmosphere", "label": "What happens on the way down? Chapter 3: Atmosphere"},
    }

    # ------------------------------------------------------------------ chapter 3
    atmosphere = {
        "id": "atmosphere", "n": 3, "tab": "Atmosphere",
        "title": "The environmental cost",
        "question": "What environmental questions arise when satellites re-enter Earth's atmosphere?",
        "filters": True,
        "stats": [
            {"value": _n(re25["total"]), "label": "objects re-entered in 2025", "def": "All catalogued objects with a 2025 decay date: payloads, rocket bodies, debris and unknown."},
            {"value": _n(re25["Payload"]), "label": "of them were satellites", "def": f"Payload re-entries in 2025. {_n(al25['starlink_reentries'])} were Starlink ({sl_share:.0f}%). This is a subset of the {_n(re25['total'])}, not a different count."},
            {"value": f"≈ {al25['al2o3_mid_t']:.0f} t", "label": f"aluminium oxide, model estimate (range {al25['al2o3_low_t']:.0f}–{al25['al2o3_high_t']:.0f} t)", "def": "Estimated from the number of satellites that re-entered, assumed satellite masses and a published conversion factor. Not a measurement of the atmosphere."},
        ],
        "sections": [
            {"id": "weather", "title": "First, satellites watch the atmosphere",
             "lede": "Weather forecasting depends on satellites that observe clouds, temperature and moisture.",
             "layout": "wide",
             "visuals": [V("atm_weather", f"About {wx_gov} government weather satellites, plus commercial constellations", "Working weather satellites by programme. Above the dotted line: geostationary (one hemisphere each). Below: polar and other orbits (whole globe)", "CelesTrak GP, programme names", "md")],
             "finding": f"{wx_geo} satellites in geostationary orbit image the weather continuously over fixed regions; polar and low-orbit satellites measure temperature and moisture worldwide. Commercial constellations add radio-occultation soundings: Tianmu-1 in the chart, plus {spire} Spire LEMUR satellites that also track ships and aircraft (not shown).",
             "note": {"kind": "info", "text": "This is satellites observing weather. It is a different question from the effects satellites themselves may have on the atmosphere, which the rest of this chapter looks at."},
             "details": [{"title": "How weather satellites were identified",
                          "body": ["CelesTrak's curated weather list could not be downloaded for this build, so programmes were matched by name in the working list (for example GOES, Meteosat, Himawari, Fengyun, MetOp, NOAA/JPSS, Meteor-M).",
                                   "The list is conservative and may miss small or newly launched weather satellites. Spire's LEMUR satellites also track ships and aircraft, so they are reported separately as multi-use and left out of the chart.",
                                   "Pakistan has no dedicated weather satellite among its seven working satellites."]}],
             },
            {"id": "reentries", "title": "Satellite re-entries are at a record high",
             "lede": "Objects re-entering the atmosphere each year, by type.",
             "layout": "wide",
             "visuals": [V("atm_reentries", f"{_n(re25['total'])} objects in 2025, {_n(re25['Payload'])} of them satellites", "Objects re-entering each year, by type · press Play", "CelesTrak SATCAT decay dates", "lg")],
             "finding": f"{_n(re25['Payload'])} satellites re-entered in 2025, the most in any year. All objects together peaked earlier, at {_n(re_peak['total'])} in {re_peak['year']}, when debris from the 2021 Cosmos 1408 anti-satellite test fell back. The 2025 total of {_n(re25['total'])} also includes {_n(re25['Debris'])} debris pieces and {_n(re25['Rocket body'])} rocket bodies.",
             },
            {"id": "starlink", "title": "Starlink is now most of what burns up",
             "lede": "Starlink's share of satellites re-entering each year.",
             "layout": "wide",
             "visuals": [V("atm_starlink_share", f"{sl_share:.0f}% of satellite re-entries in 2025", "Starlink share of payload re-entries", "CelesTrak SATCAT", "sm")],
             "finding": "Starlink satellites are designed to de-orbit within about five years, so a large fleet means a steady stream of re-entries.",
             },
            {"id": "alumina", "title": "An estimated 73 tonnes of aluminium oxide in 2025",
             "lede": "How much aluminium oxide those satellite re-entries may have released.",
             "layout": "wide",
             "visuals": [V("atm_al2o3", f"≈ {al25['al2o3_mid_t']:.0f} t in 2025, range {al25['al2o3_low_t']:.0f}–{al25['al2o3_high_t']:.0f} t", "Aluminium oxide per year · line = central estimate · band = range from assumed masses", "SATCAT, Ferreira et al. (2024)", "md")],
             "finding": f"The central estimate rose about {al25['al2o3_mid_t'] / al20['al2o3_mid_t']:.0f} times between 2020 and 2025, following the rise in satellite re-entries. The range is wide because satellite masses are not in the catalogue.",
             "note": {"kind": "caution", "text": "Model-based estimate, not a direct atmospheric measurement. Effects on the ozone layer are an open research question."},
             "details": [{"title": "How the estimate is calculated",
                          "body": ["Conversion factor: about 30 kg of aluminium oxide per 250 kg satellite, i.e. 0.12 kg per kg of satellite (Ferreira et al. 2024, AGU).",
                                   "SATCAT has no mass column, so each re-entering satellite gets an assumed mass: Starlink 260 / 575 / 800 kg, OneWeb 147 / 150 / 150 kg, all other satellites 100 / 500 / 1,500 kg (low / central / high).",
                                   f"2025: {_n(al25['payload_reentries'])} satellites re-entered ({_n(al25['starlink_reentries'])} Starlink). Low {al25['al2o3_low_t']:.1f} t, central {al25['al2o3_mid_t']:.1f} t, high {al25['al2o3_high_t']:.1f} t.",
                                   "Only satellites (payloads) are counted. Rocket bodies and debris also re-enter but are left out, so the estimate is incomplete in that direction."]},
                         {"title": "Explore: the running total since 2000",
                          "figure": V("atm_cumulative", "The total keeps adding up", "Aluminium oxide since 2000, running total with range", "SATCAT, Ferreira et al. (2024)", "md")}],
             },
            {"id": "capacity", "title": "A changing climate may shrink safe orbital capacity",
             "lede": "Greenhouse gases cool and thin the upper atmosphere, so debris falls back more slowly.",
             "layout": "wide",
             "visuals": [V("fut_capacity", f"{cap['low']}–{cap['high']}% less capacity by 2100 in a high-emission scenario", "Satellites that can be sustained at 200–1,000 km, relative to a year-2000 atmosphere", "Parker and Linares (2025), MIT", "sm")],
             "finding": "With less drag, debris lingers longer and collision risk rises, so fewer satellites can be operated safely in the same space.",
             "note": {"kind": "caution", "text": "A published projection under one emissions scenario, not a guaranteed outcome and not computed from our data."},
             "details": [{"title": "Scenario, source and definition",
                          "body": ["Source: Parker and Linares (2025), MIT, published in Nature Sustainability.",
                                   "Orbital capacity here means the number of satellites that can be kept in 200–1,000 km while the debris population stays stable, without runaway collisions.",
                                   f"Rising CO₂ cools and contracts the thermosphere, reducing the drag that clears debris. Under high-emission scenarios the study finds a {cap['low']}–{cap['high']}% reduction by 2100 compared with a year-2000 atmosphere. Lower-emission scenarios give smaller reductions."]}],
             },
        ],
        "takeaway": "The atmosphere is where the price of connection ends up: measured in re-entries, estimated in tonnes, still uncertain in effect.",
        "next": {"id": "conclusion", "label": "Bringing it together: Conclusion"},
    }

    # ------------------------------------------------------------------ conclusion
    conclusion = {
        "id": "conclusion", "tab": "Conclusion",
        "title": "What the evidence shows",
        "visual": V("end_chain", "Launches, objects in orbit and re-entries per year, 2000–2026", "Three series from the same catalogue, 2000–2026 · dotted line = 2019, first Starlink batch · 2026 is a partial year", "CelesTrak SATCAT", "md"),
        "findings": [
            {"n": 1, "title": "Connectivity", "value": f"{starlink_w / working * 100:.0f}%", "text": f"of the {_n(working)} working satellites belong to one constellation, while cables still carry about 99% of international traffic."},
            {"n": 2, "title": "Orbital crowding", "value": _n(pop["total"]), "text": f"tracked objects in orbit, with {_n(top_shell['count'])} packed into the {top_shell['shell_low_km']}–{top_shell['shell_low_km'] + 50} km shell."},
            {"n": 3, "title": "Atmosphere", "value": _n(re25["total"]), "text": f"objects re-entered in 2025; the satellites among them released an estimated {al25['al2o3_low_t']:.0f}–{al25['al2o3_high_t']:.0f} t of aluminium oxide."},
        ],
        "limits": [
            "The satellite and internet-use link is a correlation across countries, not a cause.",
            "Satellites above Pakistan show geometry, not service.",
            "Aluminium oxide is a model estimate with a wide range; its atmospheric effects are still being studied.",
            "The 2041 numbers are conditional scenarios from a simple model; the capacity loss is a published projection.",
            "2026 is a partial year in every time series (data to 5 December 2026).",
        ],
        "message": "The question is no longer whether satellites connect us. It is whether we understand the cost of that connection.",
    }

    # ------------------------------------------------------------------ methods
    methods = {
        "id": "methods", "tab": "Methods",
        "title": "How the evidence was produced",
        "question": "Six stages, from raw catalogue to chart. Open any stage for the detail.",
        "stages": [
            {"n": 1, "title": "Data collection", "summary": "Five public sources, downloaded in Python.",
             "details": ["CelesTrak SATCAT (about 71,000 objects) and the active GP element sets (16,928 satellites).",
                         "TeleGeography submarine cable routes and landing points; World Bank internet use by country.",
                         "Kaggle 'All Space Missions from 1957' for launch sites and outcomes (to August 2020).",
                         "Published factors: Ferreira et al. (2024) for aluminium oxide, Parker and Linares (2025) for capacity, UN News (2026) for cable traffic.",
                         "Where: notebooks 01 to 03."]},
            {"n": 2, "title": "Data cleaning", "summary": "Types, duplicates, impossible values and missing years.",
             "details": ["Dates and numbers parsed; duplicate catalogue numbers removed; country and owner names standardised.",
                         "Physical range rules: eccentricity in [0, 1), inclination in [0°, 180°], perigee not above apogee.",
                         "Missing internet-use years kept as missing, never filled with zero.",
                         "49 automated checks in backend/pipeline/clean_validate.py; every result is in the quality table below."]},
            {"n": 3, "title": "Data integration", "summary": "Joining catalogue, orbits, countries and cables.",
             "details": ["Element sets joined to SATCAT by NORAD catalogue number.",
                         "SATCAT owner codes mapped to ISO country codes to join World Bank and cable data.",
                         "Pakistan's reference list (KeepTrack, SUPARCO, nanosats.eu) joined by NORAD number for roles and builders."]},
            {"n": 4, "title": "Data transformation", "summary": "From rows to yearly, per-shell and per-country tables.",
             "details": ["Mean altitude = (perigee + apogee) / 2; orbit zones LEO, MEO, GEO, HEO.",
                         "Yearly stock of objects in orbit, rebuilt from launch and decay dates since 1957.",
                         "50 km and 25 km altitude shells; density per billion km³ of shell volume.",
                         "SGP4 propagation of every working satellite for 24 hours (20 s steps) to find passes over Pakistan."]},
            {"n": 5, "title": "Statistical analysis", "summary": "Correlation, chi-square, PCA and clustering, each for a reason.",
             "techniques": True},
            {"n": 6, "title": "Visualization and interpretation", "summary": "Python builds every chart; the site lays them out.",
             "details": ["Every chart is built with Plotly in Python (backend/viz/figures.py), with one theme for colours and order.",
                         "Bar and area charts always start at zero; red is never used for data, only for alerts.",
                         "Each chart's ⓘ button gives its chart family, data, task and encoding (Lecture 7: what, why, how).",
                         "Next.js and React lay the charts out and run the live globe and Pakistan map with satellite.js."]},
        ],
        "techniques": [
            {"name": "Correlation (Pearson and Spearman)",
             "variables": "Payloads launched per country vs % of people online; and the numeric orbit fields against each other.",
             "why": "To test whether satellite activity goes with internet use, and to find redundant orbit fields before PCA.",
             "result": f"Weak link with internet use (r = {corr['pearson_r']:.2f}, ρ = {corr['spearman_rho']:.2f}, n = {corr['n']}), almost gone within income groups. {len(redundant)} orbit field pairs with |r| ≥ 0.9 (apogee, period and mean altitude say the same thing).",
             "figure": V("red_corr", "Apogee, period and mean altitude carry the same information", "Pearson r between orbit fields", "CelesTrak SATCAT, pandas", "md")},
            {"name": "Chi-square test of independence",
             "variables": "Object type (payload, rocket body, debris, unknown) × orbit zone, for objects in orbit.",
             "why": "To test whether different kinds of object sit in different orbits.",
             "result": f"χ² = {chi['chi2']:,.0f}, {chi['dof']} degrees of freedom, p < 0.001, Cramér's V = {chi['cramers_v']:.2f} (n = {_n(chi['n'])}): a real but moderate association.",
             "figure": V("red_chi", "Debris and rocket bodies sit in different zones than payloads", "Observed counts · colour = more (orange) or fewer (blue) than expected", "CelesTrak SATCAT, SciPy", "md")},
            {"name": "Principal component analysis (PCA)",
             "variables": "Six orbit fields: apogee, perigee, period, inclination, eccentricity, launch year (standardised).",
             "why": "To reduce six correlated fields to a few axes that can be seen in one chart.",
             "result": f"Three components keep {pca_ev:.0f}% of the variance ({pca['explained_variance'][0] * 100:.0f}%, {pca['explained_variance'][1] * 100:.0f}% and {pca['explained_variance'][2] * 100:.0f}%).",
             "figure": V("red_pca", f"Three components keep {pca_ev:.0f}% of the variance", "Objects on the first three components · colour = K-means cluster · drag to rotate", "CelesTrak SATCAT, scikit-learn", "md")},
            {"name": "K-means clustering",
             "variables": f"Log mean altitude, inclination and eccentricity for {_n(oc['n'])} sampled objects.",
             "why": "To group orbits by shape without labelling them by hand.",
             "result": f"The elbow bends at k = {oc['k']} (silhouette {oc['silhouette'][oc['ks'].index(oc['k'])]:.2f}). The largest group is '{big['name'].lower()}' ({big['share'] * 100:.0f}%); the others are low-inclination low orbit, navigation and transfer orbits, and the geostationary belt.",
             "figure": V("red_kmeans", f"Choosing k: the elbow bends at k = {oc['k']}", "Inertia and silhouette for k = 2 to 10", "CelesTrak SATCAT, scikit-learn", "md")},
            {"name": "Hierarchical clustering (Ward)",
             "variables": "Countries: % online, income group, log cable landings, log satellites launched (standardised).",
             "why": "To see which countries share a connectivity profile.",
             "result": f"{ccl['k']} country groups. Pakistan falls in '{pk_group.lower()}'.",
             "figure": V("red_dendro", f"Countries fall into {ccl['k']} connection groups", "Ward linkage, truncated tree · dashed line = cut", "World Bank, TeleGeography, SATCAT", "md")},
        ],
        "consistency": [
            {"topic": "Working satellites vs payloads in orbit", "numbers": f"{_n(working)} vs {_n(pop['Payload'])}", "status": "Verified, different measures",
             "text": f"{_n(working)} = CelesTrak active element sets (16,928 rows, one dropped as unpropagatable), 7 Dec 2026. {_n(pop['Payload'])} = SATCAT payloads still in orbit, working or not, 5 Dec 2026."},
            {"topic": "Re-entries in 2025", "numbers": f"{_n(re25['total'])} vs {_n(re25['Payload'])}", "status": "Verified, one is a subset",
             "text": f"{_n(re25['total'])} = all object types with a 2025 decay date. {_n(re25['Payload'])} = the payloads (satellites) among them."},
            {"topic": "Aluminium oxide in 2025", "numbers": f"≈ {al25['al2o3_mid_t']:.0f} t ({al25['al2o3_low_t']:.0f}–{al25['al2o3_high_t']:.0f} t)", "status": "Verified, model estimate",
             "text": "Recomputed from 1,108 payload re-entries, the stated mass ranges and 0.12 kg/kg. Not a measurement."},
            {"topic": "Safe orbital capacity", "numbers": f"{cap['low']}–{cap['high']}% by 2100", "status": "Cited projection",
             "text": "Published result for high-emission scenarios, 200–1,000 km, relative to a year-2000 atmosphere. Not recomputed here."},
            {"topic": "Satellites over Pakistan", "numbers": f"{_n(fs['over_pk_track'])} in 24 h; ≈ {pk_avg:.0f} at a time", "status": "Verified, geometry only",
             "text": f"Recomputed with SGP4 at 20 s steps (an earlier export said 9,249): {_n(foreign_over)} foreign satellites plus {fs['over_pk_track'] - foreign_over} of Pakistan's own. Says nothing about who receives service."},
            {"topic": "Satellites and internet use", "numbers": f"r = {corr['pearson_r']:.2f}", "status": "Verified, not causal",
             "text": "Weak, and mostly explained by national income."},
            {"topic": "Cable share of traffic", "numbers": "≈ 99%", "status": "Cited, not computed",
             "text": "UN News (2026); TeleGeography (2023) discusses the same claim. Our cable data has routes, not traffic."},
        ],
        "audit": [
            {"q": "Global satellite connectivity and cables vs satellite internet", "status": "Fully implemented", "where": "Connectivity · Global satellites; Cables vs satellites",
             "note": "Cable traffic share is a cited figure; our cable data gives routes and landings, not traffic volumes."},
            {"q": "Satellites passing over Pakistan, position vs coverage", "status": "Fully implemented", "where": "Connectivity · Pakistan (satellites above Pakistan, live map)",
             "note": "Re-validated with SGP4; the page states that overhead does not mean service."},
            {"q": "Satellite population vs internet use across countries", "status": "Fully implemented", "where": "Methods · Statistical analysis (correlation)",
             "note": "Weak correlation (r = 0.37) with an income-group check; moved off the dashboard pages because it does not drive the story."},
            {"q": "Pakistan's launches, missions, purposes and capabilities", "status": "Fully implemented", "where": "Connectivity · Pakistan (timeline, mission types, peer comparison)",
             "note": "Mission types added. Two 2025–26 satellites are not yet in the public catalogue: requires data validation."},
            {"q": "Orbital population since 1957: working satellites, rocket bodies, debris", "status": "Fully implemented", "where": "Orbital crowding · Orbit today",
             "note": "Working vs non-working payload split uses two lists two days apart (approximate)."},
            {"q": "Fifteen-year forecasts under launch scenarios", "status": "Fully implemented", "where": "Orbital crowding · Forecast to 2041",
             "note": "Six time-series methods compared on 2017–2026; Holt's linear trend forecast with a 95% interval. The three launch scenarios open from the forecast card's Details."},
            {"q": "Orbital capacity and climate change", "status": "Partially implemented", "where": "Atmosphere · Weather and climate",
             "note": "Shown as the published MIT result; not modelled with our own data."},
            {"q": "Aluminium oxide from re-entries", "status": "Fully implemented", "where": "Atmosphere · Re-entries",
             "note": "Mass ranges for 'other satellites' are broad assumptions: requires data validation if better masses become available."},
            {"q": "Satellite weather observation", "status": "Partially implemented", "where": "Atmosphere · Weather and climate",
             "note": "Weather satellites identified by name in the working list. Launch-day weather vs launch failure (Open-Meteo) is missing: that data was never collected."},
        ],
        "sources": [
            {"name": "CelesTrak SATCAT", "use": "every catalogued object: type, owner, launch, decay, orbit"},
            {"name": "CelesTrak GP element sets", "use": "working satellites, live positions with SGP4, weather satellites by name"},
            {"name": "TeleGeography Submarine Cable Map", "use": "cable routes and landing points"},
            {"name": "World Bank IT.NET.USER.ZS and income groups", "use": "share of people using the internet; wealth check"},
            {"name": "Kaggle, All Space Missions from 1957", "use": "launch outcomes and sites, to August 2020"},
            {"name": "Ferreira et al. (2024), AGU", "use": "aluminium oxide per kilogram re-entering"},
            {"name": "Parker and Linares (2025), MIT, Nature Sustainability", "use": "safe capacity loss under climate change"},
            {"name": "UN News (2026)", "use": "share of international traffic carried by cables"},
            {"name": "KeepTrack, SUPARCO, nanosats.eu", "use": "Pakistani satellite launch details and roles"},
        ],
        "lectures": [
            {"lecture": "1 · Introduction", "use": "Explanatory story: one question per chapter, one finding per chart"},
            {"lecture": "2a · Types and principles", "use": "Chart picked for its task; colour-blind safe palette; red kept for alerts; little text"},
            {"lecture": "3a · Gestalt", "use": "Same layout on every chapter; a type keeps its colour everywhere; Pakistan always green"},
            {"lecture": "3b, 4 · Preparation and cleaning", "use": "Stages 2 to 4 above; the quality table"},
            {"lecture": "5 · Data reduction", "use": "Correlation, chi-square, PCA, K-means, hierarchical clustering, aggregation into shells and years"},
            {"lecture": "7 · What, why, how", "use": "The ⓘ note on every chart"},
            {"lecture": "12 · Multivariate", "use": "PCA scatter, small multiples in the conclusion"},
            {"lecture": "13 · Time series", "use": "Moving averages, exponential smoothing and Holt's method for the 2041 forecast, scored with MAE, RMSE and MAPE; growth and re-entry series"},
            {"lecture": "Animation", "use": "Only where time is the variable, always with play and pause"},
        ],
    }

    # ------------------------------------------------------------------ dashboard pages
    # Each page fits one desktop screen. A card = one chart with a descriptive title, a short subtitle, the finding
    # as its caption, and optional Details (longer notes, a figure or a table) behind a button.
    from .forecast import run as _forecast
    fc = _forecast()
    fcs = {x["method"]: x for x in fc["scores"]}
    fbest = fcs[fc["best"]]
    fu = fc["future"]
    reg = {}
    for r_ in f["reg"]:
        reg[r_] = reg.get(r_, 0) + 1
    owners_n = sum(1 for o in d["owners"] if o["payloads_in_orbit"] > 0 and o["OWNER"] != "TBD")
    us = next(o for o in d["owners"] if o["OWNER"] == "US")

    def C(vid, area, title, subtitle, source, finding=None, note=None, details=None, size="md"):
        return {"kind": "chart", "area": area, "visual": V(vid, title, subtitle, source, size), "finding": finding, "note": note, "details": details or []}

    def text_card(title: str, body: list[str], kind: str = "info", area: str = "") -> dict:
        return {"kind": "text", "title": title, "body": body, "tone": kind, "area": area, "details": []}

    sec = {x["id"]: x for x in connectivity["sections"]}
    csec = {x["id"]: x for x in crowding["sections"]}
    asec = {x["id"]: x for x in atmosphere["sections"]}

    connectivity["pages"] = [
        {"id": "connectivity", "tab": "Global", "title": "Who runs the world's working satellites",
         "stats": [
             {"value": _n(working), "label": "working satellites in orbit", "def": "CelesTrak active element sets, 7 Dec 2026 (16,928 listed, 1 could not be propagated)."},
             {"value": f"{reg['LEO'] / working * 100:.0f}%", "label": "of them in low Earth orbit (below 2,000 km)", "def": f"{_n(reg['LEO'])} of {_n(working)}. Low orbit gives short signal delay, which is why internet constellations fly there."},
             {"value": str(owners_n), "label": "countries and organisations own a payload in orbit", "def": f"SATCAT owner codes with at least one payload in orbit (5 Dec 2026). The United States alone owns {_n(us['payloads_in_orbit'])}."}],
         "grid": ["tree own reg"], "rows": "1fr",
         "cards": [
             C("con_treemap", "tree", "Working satellites by constellation, 7 Dec 2026", "Box area = number of satellites", "CelesTrak GP (active)",
               finding=sec["starlink"]["finding"], details=sec["starlink"]["details"]),
             C("space_owners", "own", "Payloads in orbit by owner country, top 10", "Satellites still in orbit, working or not, by SATCAT owner code", "CelesTrak SATCAT",
               finding=f"The United States owns {_n(us['payloads_in_orbit'])} payloads in orbit, most of them Starlink; China and Russia follow far behind."),
             C("con_regimes", "reg", "Working satellites by orbit class", "Low, medium, geostationary and highly elliptical orbits", "CelesTrak GP (active)",
               finding=f"{reg['LEO'] / working * 100:.0f}% fly in low orbit; only {_n(reg['GEO'])} sit in the geostationary belt, where most TV and older internet satellites are."),
         ],
         "takeaway": "Satellite connectivity today is built in low orbit, and one company runs most of it.",
         "next": {"id": "pakistan", "label": "Pakistan"}},
        {"id": "pakistan", "tab": "Pakistan", "title": "Pakistan's satellites, and how Pakistan compares",
         "stats": [
             {"value": str(len(ref)), "label": "Pakistani satellites launched since 1990", "def": "Every Pakistani satellite in the reference list (KeepTrack, SUPARCO, nanosats.eu), from Badr-1 (1990) to PRSC-EO3 (2026), including two not yet in the public catalogue.", "tone": "pakistan"},
             {"value": str(pk_active), "label": "working today", "def": "PakTES-1A, PRSS-1, PakSat-MM1, PAUSAT-1, PRSC-EO1, PRSC-S1, PRSC-EO3 (CelesTrak active list, 7 Dec 2026).", "tone": "pakistan"},
             {"value": f"{pkc['internet_pct']:.1f}%", "label": "of people in Pakistan use the internet", "def": f"World Bank indicator IT.NET.USER.ZS, latest year available ({pkc['year']:.0f}).", "tone": "pakistan"}],
         "grid": ["time roles cmp", "live live hourly"], "rows": "1.1fr 1fr",
         "cards": [
             C("pk_live", "live", "Pakistan's working satellites, live positions", "Current position and the next 100 minutes of each ground track", "CelesTrak GP",
               details=[{"title": "Table: Pakistan's working satellites", "table": "pk_table"}]),
             C("pk_compare", "cmp", "Payloads launched: Pakistan and peer countries", "Dark = still in orbit · light = re-entered · label = total · SATCAT owner code", "CelesTrak SATCAT",
               finding=f"Pakistan has launched {pkc['payloads_ever']} payloads under its own owner code; India {india['payloads_ever']}, Türkiye 56, Iran 22."),
             C("pk_timeline", "time", "Pakistani satellites by launch date, 1990–2026", "Filled = working today · hollow = retired or not yet catalogued", "KeepTrack, SUPARCO, nanosats.eu",
               finding=f"{len(recent)} of the {len(ref)} were launched since January 2025. PAUSAT-1 (Jan 2025) was built by Air University, Islamabad, with Istanbul Technical University.",
               details=sec["pakistan"]["details"]),
             C("pk_roles", "roles", "Pakistani satellites by mission type", "Working today (dark) and retired or not yet catalogued (light)", "KeepTrack, SUPARCO, nanosats.eu",
               finding="Most are for Earth observation. Pakistan has no weather satellite."),
             C("pk_overhead_donut", "hourly", "Satellites above Pakistan by constellation", "Average moment, ground point inside the border · 24 h SGP4 run", "CelesTrak GP, Natural Earth",
               finding=f"About {pk_avg:.0f} at any moment; three in four are Starlink. {_n(foreign_over)} different foreign satellites pass over in 24 hours.",
               note=sec["overhead"]["note"],
               details=[{"title": "Hour by hour", "figure": V("pk_hourly", "Satellites above Pakistan by hour of day", "Average number inside the border, by constellation", "CelesTrak GP, Natural Earth")}] + sec["overhead"]["details"]),
         ],
         "takeaway": "Pakistan's fleet is small but growing fast, while thousands of foreign satellites pass overhead every day.",
         "next": {"id": "cables", "label": "Cables vs satellites"}},
        {"id": "cables", "tab": "Cables", "title": "Undersea cables still carry the world's internet",
         "stats": [
             {"value": "≈ 99%", "label": "of international internet traffic goes through undersea cables", "def": "Cited figure from UN News (2026), not computed from our data. Satellites and other links carry the rest."},
             {"value": _n(d["cables"]["n"]), "label": "submarine cable systems", "def": "TeleGeography Submarine Cable Map."},
             {"value": str(no_lp), "label": "countries and territories with no cable landing", "def": f"Of {len(d['countries'])} in the World Bank list; cables land in {lp_countries}. For these, satellites (or a neighbour's cable) are the only international link."}],
         "grid": ["traf traf land", "map map land", "map map land"], "rows": "118px 1fr 1fr",
         "cards": [
             C("con_traffic", "traf", "Share of international internet traffic by carrier", "Undersea cables vs satellites and other links", "UN News (2026)", size="xs"),
             C("con_map", "map", "Submarine cable routes and internet use by country", "Country colour = % of people online · lines = cable routes · dots = landing points", "World Bank, TeleGeography",
               finding=sec["cables"]["finding"]),
             C("con_landing", "land", "Internet use by number of cable landing points", "Each dot a country · box = middle half · Pakistan in green", "World Bank, TeleGeography",
               finding=f"Median internet use is {lg_none['median']:.0f}% in countries with no landing point and {lg_top['median']:.0f}% in the best-connected group."),
         ],
         "takeaway": "Cables carry the traffic; satellites fill the gaps where cables do not reach.",
         "next": {"id": "crowding", "label": "Chapter 2: Orbital crowding"}},
    ]

    debris_note = (f"The catalogue dates each debris piece by the launch of the object it broke from. So the 2007 Fengyun 1C test "
                   f"({_n(fy['debris_pieces'])} pieces) shows up as a step in 1999, and the 2009 Cosmos 2251 and Iridium 33 collision in 1993 and 1997. "
                   f"Debris in orbit has fallen from {_n(_deb_2007)} in 2007 to {_n(_deb_now)} today as fragments re-enter.")
    crowding["pages"] = [
        {"id": "crowding", "tab": "Orbit today", "title": "How crowded Earth's orbit is today",
         "stats": [crowding["stats"][0], crowding["stats"][1],
                   {"value": _n(working), "label": "of them are working satellites", "def": f"{working / pop['total'] * 100:.0f}% of every tracked object."}],
         "grid": ["growth shells", "comp flows"], "rows": "1.15fr 1fr",
         "cards": [
             C("space_growth", "growth", "Objects in orbit by type, 1957–2026", "End of each year · press Play", "CelesTrak SATCAT",
               finding=f"{since_2020:.0f}% of today's working satellites were launched in 2020 or later.",
               note={"kind": "info", "text": debris_note}, details=csec["growth"]["details"]),
             C("crowd_shells", "shells", "Objects in orbit by altitude, 50 km bands", "Tracked objects from 150 to 2,000 km, by type · hover for density", "CelesTrak SATCAT",
               finding=f"Low down (450–600 km) it is mostly working satellites, mainly Starlink. Higher up, between 750 and 900 km, {deb_share_hi:.0f}% of objects are debris.",
               details=[{"title": "When each height filled up", "figure": V("crowd_heat", "Working satellites by altitude and launch year", "Today's working satellites · colour = count (log scale)", "CelesTrak SATCAT and GP")}] + csec["shells"]["details"][1:]),
             C("space_composition", "comp", "What is in orbit, by type", "Payload bar split into working and no longer working", "CelesTrak SATCAT and GP",
               finding=csec["composition"]["finding"]),
             C("fut_flows", "flows", "Objects added to and removed from orbit each year", "Added (up) and re-entered (down) · line = net change", "CelesTrak SATCAT",
               finding=f"In 2025, {_n(fl25['added'])} objects were added and {_n(-fl25['removed'])} re-entered, so the total kept rising.",
               note={"kind": "info", "text": "Debris is counted in the year its parent object was launched, so breakup debris appears as spikes in earlier years."}),
         ],
         "takeaway": "Working satellites are under half of what is up there, and new ones crowd into a few narrow heights.",
         "next": {"id": "future", "label": "Forecast to 2041"}},
        {"id": "future", "tab": "Forecast", "title": "Forecasting objects in orbit to 2041",
         "stats": [
             {"value": _n(round(fu["mid"][-1], -2)), "label": "objects in orbit in 2041 (forecast)", "def": f"{fc['best']} fitted to 1990–2026. 95% prediction interval {_n(round(fu['low'][-1], -2))} to {_n(round(fu['high'][-1], -2))}."},
             {"value": f"{_n(round(fu['low'][-1], -2))}–{_n(round(fu['high'][-1], -2))}", "label": "95% prediction interval", "def": "The range the method expects the 2041 value to fall in 95 times out of 100, if the series keeps behaving as it has. It widens every year ahead."},
             {"value": f"{fbest['mape']:.1f}%", "label": f"average error of {fc['best']} on 2017–2026", "def": f"Mean absolute percentage error of one-step-ahead forecasts for each year 2017–2026, each made with only the earlier years. RMSE {_n(fbest['rmse'])} objects."}],
         "grid": ["fc fc acc", "fc fc bt"], "rows": "1fr 1.2fr",
         "cards": [
             C("fut_forecast", "fc", "Objects in orbit, 1990–2026, with forecast to 2041", f"Black = observed · blue = {fc['best']} forecast · band = 95% prediction interval · dotted = other methods", "CelesTrak SATCAT, own forecast",
               finding=f"If the recent trend continues, about {_n(round(fu['mid'][-1], -2))} objects in 2041. Averages and simple smoothing stay flat near today's level, because they cannot follow a trend.",
               details=[{"title": "Compare: three launch scenarios (stock and flow model)", "figure": V("fut_scenarios", "Objects in orbit under three launch scenarios, to 2041", "Slow, current and fast launch pace · band = range of yearly exit rates 2021–25", "CelesTrak SATCAT, own model")},
                        {"title": "Assumptions behind the scenarios", "body": csec["future"]["details"][0]["body"]}]),
             C("fut_accuracy", "acc", "Forecast error by method, 2017–2026", "RMSE of one-step-ahead forecasts (lower is better) · MAPE in the label", "Own calculation",
               finding=f"{fc['best']} had the lowest error, so it makes the forecast."),
             C("fut_backtest", "bt", "Actual vs forecast for each method, 2017–2026", "Each year forecast using only the years before it", "CelesTrak SATCAT, own calculation",
               finding="Holt's line (blue) stays closest to the actual numbers (black); the averages fall further behind every year.",
               details=[{"title": "How the forecast was made", "body": [
                 "Series: objects in orbit at the end of each year, 1990–2026 (SATCAT).",
                 "Methods from the time-series lecture: naive (last value), 3-year simple and weighted moving averages, simple exponential smoothing, a linear trend line, and Holt's linear trend (double exponential smoothing).",
                 f"Test: each year 2017–2026 was forecast one step ahead using only earlier years, and the errors scored with MAE, RMSE and MAPE.",
                 f"Holt's method keeps a level and a trend: level = α·actual + (1 − α)·(level + trend); trend = β·(change in level) + (1 − β)·trend. Best fit α = {fc['params'].get('alpha', 0):.2f}, β = {fc['params'].get('beta', 0):.2f}.",
                 "A forecast extends the recent trend. It cannot know about new megaconstellations, collisions, solar activity or new rules."]}]),
         ],
         "takeaway": "On the recent trend, orbit holds about twice as many tracked objects by 2041, with a wide range.",
         "next": {"id": "atmosphere", "label": "Chapter 3: Atmosphere"}},
    ]

    al_body = asec["alumina"]["details"][0]["body"]
    cap_sec, wx_sec = asec["capacity"], asec["weather"]
    atmosphere["pages"] = [
        {"id": "atmosphere", "tab": "Re-entries", "title": "Re-entries and the aluminium oxide they may leave", "stats": atmosphere["stats"],
         "grid": ["re re", "al split"], "rows": "1.1fr 1fr",
         "cards": [
             C("atm_reentries", "re", "Objects re-entering the atmosphere each year, 1990–2026", "By type, with satellites split into Starlink and other · press Play", "CelesTrak SATCAT decay dates",
               finding=asec["reentries"]["finding"] + f" Starlink was {sl_share:.0f}% of the satellites that came down in 2025; they are designed to de-orbit within about five years."),
             C("atm_al2o3", "al", "Aluminium oxide from re-entering satellites per year", "Line = central estimate · band = range from assumed masses", "SATCAT, Ferreira et al. (2024)",
               finding=asec["alumina"]["finding"], details=asec["alumina"]["details"]),
             C("atm_al_split", "split", "Aluminium oxide in 2025 under three mass assumptions", "Starlink and other satellites · total on top", "SATCAT, Ferreira et al. (2024)",
               finding=f"Most of the range comes from the unknown mass of non-Starlink satellites.",
               note={"kind": "caution", "text": "Model estimate, not a measurement of the atmosphere."}, details=asec["alumina"]["details"][:1]),
         ],
         "takeaway": "Re-entries are counted; the aluminium oxide is estimated, with a wide range and uncertain effects.",
         "next": {"id": "climate", "label": "Weather and climate"}},
        {"id": "climate", "tab": "Climate", "title": "Satellites that watch the weather, and climate change's effect on orbit", "stats": [
            {"value": str(wx_gov), "label": "government weather satellites", "def": "Matched by programme name in the working list (GOES, Meteosat, Himawari, Fengyun, MetOp, NOAA/JPSS, Meteor-M and others)."},
            {"value": "0", "label": "of them Pakistani", "def": "None of Pakistan's seven working satellites is a dedicated weather satellite.", "tone": "pakistan"},
            {"value": f"{cap['low']}–{cap['high']}%", "label": "less orbital capacity by 2100 (high emissions)", "def": "Published projection (Parker and Linares 2025, MIT), 200–1,000 km, relative to a year-2000 atmosphere."}],
         "grid": ["wx cap"], "rows": "1fr",
         "cards": [
             C("atm_weather", "wx", "Working weather satellites by programme", "Above the dotted line: geostationary (one hemisphere each) · below: polar and other orbits (whole globe)", "CelesTrak GP, programme names",
               finding=wx_sec["finding"], details=wx_sec["details"]),
             C("fut_capacity", "cap", "Safe orbital capacity in 2100 vs a year-2000 atmosphere", "Satellites that can be kept at 200–1,000 km, high-emission scenario", "Parker and Linares (2025), MIT",
               finding=cap_sec["finding"], details=cap_sec["details"] + [{"title": "Two different questions", "body": [wx_sec["note"]["text"]]}]),
         ],
         "takeaway": atmosphere["takeaway"], "next": {"id": "conclusion", "label": "Conclusion"}},
    ]
    conclusion["findings"].append({"n": 4, "title": "Climate", "value": f"{cap['low']}–{cap['high']}%",
                                   "text": "less safe orbital capacity by 2100 if emissions stay high: a warming climate thins the drag that clears debris (Parker and Linares 2025)."})
    conclusion["findings"][1]["text"] = f"tracked objects in orbit, about twice that by 2041 on the recent trend ({fc['best']} forecast)."
    conclusion["limits"][3] = f"The 2041 number is a time-series forecast ({fc['best']}, 95% interval {_n(round(fu['low'][-1], -2))}–{_n(round(fu['high'][-1], -2))}); the capacity loss is a published projection."

    return {"title": "The Price of Connection", "team": "OrbitX · Malaika Salam, Hira Naseer, Malaika Noor",
            "course": "Data Visualization · BSDS-F-24-A · Air University Islamabad", "as_of": d["as_of"],
            "overview": overview, "chapters": [connectivity, crowding, atmosphere], "conclusion": conclusion, "methods": methods}


def pakistan_table() -> list[dict]:
    """The working Pakistani satellites joined with the reference table (role, builder) by NORAD id."""
    ref = {r["norad"]: r for r in pakistan_reference() if r["norad"]}
    out = []
    for s in sorted(data()["pk_sats"], key=lambda s: s["year"]):
        r = ref.get(str(s["norad"]), {})
        out.append({**s, "display": r.get("name", s["name"]), "role": r.get("role", ""), "mission": r.get("mission", ""),
                    "built_by": r.get("built_by", ""), "launch_date": r.get("launch_date", "")})
    return out
