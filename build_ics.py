#!/usr/bin/env python3
"""Generate World Cup 2026 .ics calendar (all 104 matches).
Times stored in UTC; calendar apps display in the user's local timezone (Pacific for this user).
Stable UIDs: group stage = wc2026-g{group}-{slug1}-{slug2}@claude.ai ; knockout = wc2026-match-{N}@claude.ai
Regenerate with same UIDs (and bump SEQUENCE) when knockout teams are revealed so re-import updates events.
"""
from datetime import datetime, timedelta
import re

# Venue: (display name/location, UTC offset hours during tournament)
V = {
    "MXC": ("Estadio Azteca, Mexico City, Mexico", -6),
    "GDL": ("Estadio Akron, Zapopan (Guadalajara), Mexico", -6),
    "MTY": ("Estadio BBVA, Guadalupe (Monterrey), Mexico", -6),
    "TOR": ("BMO Field, Toronto, Canada", -4),
    "VAN": ("BC Place, Vancouver, Canada", -7),
    "LA":  ("SoFi Stadium, Inglewood, CA, USA", -7),
    "SF":  ("Levi's Stadium, Santa Clara, CA, USA", -7),
    "SEA": ("Lumen Field, Seattle, WA, USA", -7),
    "HOU": ("NRG Stadium, Houston, TX, USA", -5),
    "DAL": ("AT&T Stadium, Arlington, TX, USA", -5),
    "KC":  ("Arrowhead Stadium, Kansas City, MO, USA", -5),
    "ATL": ("Mercedes-Benz Stadium, Atlanta, GA, USA", -4),
    "MIA": ("Hard Rock Stadium, Miami Gardens, FL, USA", -4),
    "BOS": ("Gillette Stadium, Foxborough, MA, USA", -4),
    "PHI": ("Lincoln Financial Field, Philadelphia, PA, USA", -4),
    "NYNJ": ("MetLife Stadium, East Rutherford, NJ, USA", -4),
}

# Group stage: (month, day, local HH:MM, venue, group, team1, team2)
GS = [
 (6,11,"13:00","MXC","A","Mexico","South Africa"),
 (6,11,"20:00","GDL","A","South Korea","Czechia"),
 (6,12,"15:00","TOR","B","Canada","Bosnia and Herzegovina"),
 (6,12,"18:00","LA","D","USA","Paraguay"),
 (6,13,"12:00","SF","B","Qatar","Switzerland"),
 (6,13,"18:00","NYNJ","C","Brazil","Morocco"),
 (6,13,"21:00","BOS","C","Haiti","Scotland"),
 (6,13,"18:00","VAN","D","Australia","Turkiye"),
 (6,14,"12:00","HOU","E","Germany","Curacao"),
 (6,14,"15:00","DAL","F","Netherlands","Japan"),
 (6,14,"19:00","PHI","E","Ivory Coast","Ecuador"),
 (6,14,"20:00","MTY","F","Sweden","Tunisia"),
 (6,15,"12:00","ATL","H","Spain","Cape Verde"),
 (6,15,"12:00","VAN","G","Belgium","Egypt"),
 (6,15,"18:00","MIA","H","Saudi Arabia","Uruguay"),
 (6,15,"18:00","LA","G","Iran","New Zealand"),
 (6,16,"15:00","NYNJ","I","France","Senegal"),
 (6,16,"18:00","BOS","I","Iraq","Norway"),
 (6,16,"20:00","KC","J","Argentina","Algeria"),
 (6,16,"21:00","SF","J","Austria","Jordan"),
 (6,17,"12:00","HOU","K","Portugal","DR Congo"),
 (6,17,"15:00","DAL","L","England","Croatia"),
 (6,17,"19:00","TOR","L","Ghana","Panama"),
 (6,17,"20:00","MXC","K","Uzbekistan","Colombia"),
 (6,18,"12:00","ATL","A","Czechia","South Africa"),
 (6,18,"12:00","LA","B","Switzerland","Bosnia and Herzegovina"),
 (6,18,"15:00","VAN","B","Canada","Qatar"),
 (6,18,"19:00","GDL","A","Mexico","South Korea"),
 (6,19,"12:00","SEA","D","USA","Australia"),
 (6,19,"18:00","BOS","C","Scotland","Morocco"),
 (6,19,"20:30","PHI","C","Brazil","Haiti"),
 (6,19,"21:00","SF","D","Turkiye","Paraguay"),
 (6,20,"12:00","HOU","F","Netherlands","Sweden"),
 (6,20,"16:00","TOR","E","Germany","Ivory Coast"),
 (6,20,"19:00","KC","E","Ecuador","Curacao"),
 (6,20,"22:00","MTY","F","Tunisia","Japan"),
 (6,21,"12:00","ATL","H","Spain","Saudi Arabia"),
 (6,21,"12:00","LA","G","Belgium","Iran"),
 (6,21,"18:00","MIA","H","Uruguay","Cape Verde"),
 (6,21,"18:00","VAN","G","New Zealand","Egypt"),
 (6,22,"12:00","DAL","J","Argentina","Austria"),
 (6,22,"17:00","PHI","I","France","Iraq"),
 (6,22,"20:00","NYNJ","I","Norway","Senegal"),
 (6,22,"20:00","SF","J","Jordan","Algeria"),
 (6,23,"12:00","HOU","K","Portugal","Uzbekistan"),
 (6,23,"16:00","BOS","L","England","Ghana"),
 (6,23,"19:00","TOR","L","Panama","Croatia"),
 (6,23,"20:00","GDL","K","Colombia","DR Congo"),
 (6,24,"12:00","VAN","B","Switzerland","Canada"),
 (6,24,"12:00","SEA","B","Bosnia and Herzegovina","Qatar"),
 (6,24,"18:00","MIA","C","Scotland","Brazil"),
 (6,24,"18:00","ATL","C","Morocco","Haiti"),
 (6,24,"19:00","MXC","A","Czechia","Mexico"),
 (6,24,"19:00","MTY","A","South Africa","South Korea"),
 (6,25,"16:00","NYNJ","E","Ecuador","Germany"),
 (6,25,"16:00","PHI","E","Curacao","Ivory Coast"),
 (6,25,"18:00","DAL","F","Japan","Sweden"),
 (6,25,"18:00","KC","F","Tunisia","Netherlands"),
 (6,25,"19:00","LA","D","Turkiye","USA"),
 (6,25,"19:00","SF","D","Paraguay","Australia"),
 (6,26,"15:00","BOS","I","Norway","France"),
 (6,26,"15:00","TOR","I","Senegal","Iraq"),
 (6,26,"19:00","HOU","H","Cape Verde","Saudi Arabia"),
 (6,26,"18:00","GDL","H","Uruguay","Spain"),
 (6,26,"20:00","SEA","G","Egypt","Iran"),
 (6,26,"20:00","VAN","G","New Zealand","Belgium"),
 (6,27,"17:00","NYNJ","L","Panama","England"),
 (6,27,"17:00","PHI","L","Croatia","Ghana"),
 (6,27,"19:30","MIA","K","Colombia","Portugal"),
 (6,27,"19:30","ATL","K","DR Congo","Uzbekistan"),
 (6,27,"21:00","KC","J","Algeria","Austria"),
 (6,27,"21:00","DAL","J","Jordan","Argentina"),
]

# Knockout: (match no, month, day, local HH:MM, venue, stage, team1, team2)
KO = [
 (73,6,28,"12:00","LA","Round of 32","2A","2B"),
 (76,6,29,"12:00","HOU","Round of 32","1C","2F"),
 (74,6,29,"16:30","BOS","Round of 32","1E","3rd A/B/C/D/F"),
 (75,6,29,"19:00","MTY","Round of 32","1F","2C"),
 (78,6,30,"12:00","DAL","Round of 32","2E","2I"),
 (77,6,30,"17:00","NYNJ","Round of 32","1I","3rd C/D/F/G/H"),
 (79,6,30,"19:00","MXC","Round of 32","1A","3rd C/E/F/H/I"),
 (80,7,1,"12:00","ATL","Round of 32","1L","3rd E/H/I/J/K"),
 (82,7,1,"13:00","SEA","Round of 32","1G","3rd A/E/H/I/J"),
 (81,7,1,"17:00","SF","Round of 32","1D","3rd B/E/F/I/J"),
 (84,7,2,"12:00","LA","Round of 32","1H","2J"),
 (83,7,2,"19:00","TOR","Round of 32","2K","2L"),
 (85,7,2,"20:00","VAN","Round of 32","1B","3rd E/F/G/I/J"),
 (88,7,3,"13:00","DAL","Round of 32","2D","2G"),
 (86,7,3,"18:00","MIA","Round of 32","1J","2H"),
 (87,7,3,"20:30","KC","Round of 32","1K","3rd D/E/I/J/L"),
 (90,7,4,"12:00","HOU","Round of 16","W73","W75"),
 (89,7,4,"17:00","PHI","Round of 16","W74","W77"),
 (91,7,5,"16:00","NYNJ","Round of 16","W76","W78"),
 (92,7,5,"18:00","MXC","Round of 16","W79","W80"),
 (93,7,6,"14:00","DAL","Round of 16","W83","W84"),
 (94,7,6,"17:00","SEA","Round of 16","W81","W82"),
 (95,7,7,"12:00","ATL","Round of 16","W86","W88"),
 (96,7,7,"13:00","VAN","Round of 16","W85","W87"),
 (97,7,9,"16:00","BOS","Quarterfinal","W89","W90"),
 (98,7,10,"12:00","LA","Quarterfinal","W93","W94"),
 (99,7,11,"17:00","MIA","Quarterfinal","W91","W92"),
 (100,7,11,"20:00","KC","Quarterfinal","W95","W96"),
 (101,7,14,"14:00","DAL","Semifinal","W97","W98"),
 (102,7,15,"15:00","ATL","Semifinal","W99","W100"),
 (103,7,18,"17:00","MIA","Third Place Match","L101","L102"),
 (104,7,19,"15:00","NYNJ","Final","W101","W102"),
]

PT_OFFSET = -7  # Pacific Daylight Time during tournament

def to_utc(month, day, hhmm, venue):
    h, m = map(int, hhmm.split(":"))
    local = datetime(2026, month, day, h, m)
    return local - timedelta(hours=V[venue][1])

def pt_str(utc):
    pt = utc + timedelta(hours=PT_OFFSET)
    return pt.strftime("%A, %B %-d, %Y at %-I:%M %p PT")


FLAGS = {
 "Mexico":"\U0001F1F2\U0001F1FD","South Africa":"\U0001F1FF\U0001F1E6",
 "South Korea":"\U0001F1F0\U0001F1F7","Czechia":"\U0001F1E8\U0001F1FF",
 "Canada":"\U0001F1E8\U0001F1E6","Bosnia and Herzegovina":"\U0001F1E7\U0001F1E6",
 "Qatar":"\U0001F1F6\U0001F1E6","Switzerland":"\U0001F1E8\U0001F1ED",
 "Brazil":"\U0001F1E7\U0001F1F7","Morocco":"\U0001F1F2\U0001F1E6",
 "Haiti":"\U0001F1ED\U0001F1F9",
 "Scotland":"\U0001F3F4\U000E0067\U000E0062\U000E0073\U000E0063\U000E0074\U000E007F",
 "USA":"\U0001F1FA\U0001F1F8","Paraguay":"\U0001F1F5\U0001F1FE",
 "Australia":"\U0001F1E6\U0001F1FA","Turkiye":"\U0001F1F9\U0001F1F7",
 "Germany":"\U0001F1E9\U0001F1EA","Curacao":"\U0001F1E8\U0001F1FC",
 "Ivory Coast":"\U0001F1E8\U0001F1EE","Ecuador":"\U0001F1EA\U0001F1E8",
 "Netherlands":"\U0001F1F3\U0001F1F1","Japan":"\U0001F1EF\U0001F1F5",
 "Sweden":"\U0001F1F8\U0001F1EA","Tunisia":"\U0001F1F9\U0001F1F3",
 "Belgium":"\U0001F1E7\U0001F1EA","Egypt":"\U0001F1EA\U0001F1EC",
 "Iran":"\U0001F1EE\U0001F1F7","New Zealand":"\U0001F1F3\U0001F1FF",
 "Spain":"\U0001F1EA\U0001F1F8","Cape Verde":"\U0001F1E8\U0001F1FB",
 "Saudi Arabia":"\U0001F1F8\U0001F1E6","Uruguay":"\U0001F1FA\U0001F1FE",
 "France":"\U0001F1EB\U0001F1F7","Senegal":"\U0001F1F8\U0001F1F3",
 "Iraq":"\U0001F1EE\U0001F1F6","Norway":"\U0001F1F3\U0001F1F4",
 "Argentina":"\U0001F1E6\U0001F1F7","Algeria":"\U0001F1E9\U0001F1FF",
 "Austria":"\U0001F1E6\U0001F1F9","Jordan":"\U0001F1EF\U0001F1F4",
 "Portugal":"\U0001F1F5\U0001F1F9","DR Congo":"\U0001F1E8\U0001F1E9",
 "Uzbekistan":"\U0001F1FA\U0001F1FF","Colombia":"\U0001F1E8\U0001F1F4",
 "England":"\U0001F3F4\U000E0067\U000E0062\U000E0065\U000E006E\U000E0067\U000E007F",
 "Croatia":"\U0001F1ED\U0001F1F7","Ghana":"\U0001F1EC\U0001F1ED",
 "Panama":"\U0001F1F5\U0001F1E6",
}
def disp(team):
    return f"{FLAGS[team]} {team}" if team in FLAGS else team

def slug(s):
    return re.sub(r"[^a-z0-9]+", "", s.lower())

def esc(s):
    return s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")

def fold(line):
    out, enc = [], line.encode("utf-8")
    while len(enc) > 73:
        cut = 73
        while cut > 0 and (enc[cut] & 0xC0) == 0x80:
            cut -= 1
        out.append(enc[:cut].decode("utf-8"))
        enc = b" " + enc[cut:]
    out.append(enc.decode("utf-8"))
    return "\r\n".join(out)

# Build unified match list
matches = []
for (mo, d, t, ven, grp, t1, t2) in GS:
    utc = to_utc(mo, d, t, ven)
    matches.append(dict(kind="GS", group=grp, t1=t1, t2=t2, venue=ven, utc=utc,
                        dur=135, summary=f"Group {grp}: {disp(t1)} vs {disp(t2)}",
                        uid=f"wc2026-g{grp.lower()}-{slug(t1)}-{slug(t2)}@claude.ai"))
for (n, mo, d, t, ven, stage, t1, t2) in KO:
    utc = to_utc(mo, d, t, ven)
    matches.append(dict(kind="KO", stage=stage, n=n, t1=t1, t2=t2, venue=ven, utc=utc,
                        dur=165, summary=f"{stage}: {disp(t1)} vs {disp(t2)}",
                        uid=f"wc2026-match-{n}@claude.ai"))

# Detect simultaneous kickoffs (for SiriusXM channel note)
from collections import Counter
counts = Counter(m["utc"] for m in matches)

assert len(matches) == 104, len(matches)
assert len({m["uid"] for m in matches}) == 104

now = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
lines = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Claude//World Cup 2026 Calendar//EN",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
    "X-WR-CALNAME:World Cup 2026",
    "REFRESH-INTERVAL;VALUE=DURATION:PT6H",
    "X-PUBLISHED-TTL:PT6H",
    "X-WR-CALDESC:All 104 matches of the 2026 FIFA World Cup (USA/Mexico/Canada)"
    " with venues\\, US broadcast info\\, and SiriusXM channels. Knockout"
    " placeholders update on re-import (stable UIDs).",
]

for m in sorted(matches, key=lambda x: x["utc"]):
    venue_name = V[m["venue"]][0]
    simultaneous = counts[m["utc"]] > 1
    sxm = ("SiriusXM: Ch. 83 or Ch. 157 - simultaneous kickoff\\,"
           " check SiriusXM.com/Sports"
           if simultaneous else
           "SiriusXM: Ch. 83")
    desc_parts = []
    if m["kind"] == "GS":
        desc_parts.append(f"Stage: Group Stage - Group {m['group']}")
    else:
        desc_parts.append(f"Stage: {m['stage']} (Match {m['n']})")
        desc_parts.append("Teams TBD - placeholders will be updated once the"
                          " bracket is set (re-import the refreshed file).")
    desc_parts.append(f"Kickoff: {pt_str(m['utc'])}")
    desc_parts.append(f"Venue: {venue_name}")
    desc_parts.append("Watch (English): FOX or FS1 - streaming on FOX One &"
                      " FOX Sports App")
    desc_parts.append("Watch (Spanish): Telemundo / Universo - streaming on"
                      " Peacock")
    desc_parts.append(sxm)
    desc_parts.append("Spanish radio: Futbol de Primera")
    desc = "\\n".join(desc_parts)

    ev = [
        "BEGIN:VEVENT",
        f"UID:{m['uid']}",
        "SEQUENCE:1",
        f"DTSTAMP:{now}",
        f"DTSTART:{m['utc'].strftime('%Y%m%dT%H%M%SZ')}",
        f"DTEND:{(m['utc'] + timedelta(minutes=m['dur'])).strftime('%Y%m%dT%H%M%SZ')}",
        f"SUMMARY:{esc(m['summary'])}",
        f"LOCATION:{esc(venue_name)}",
        f"DESCRIPTION:{desc}",
        "STATUS:CONFIRMED",
        "TRANSP:OPAQUE",
        "BEGIN:VALARM",
        "ACTION:DISPLAY",
        f"DESCRIPTION:{esc(m['summary'])} starts in 15 minutes",
        "TRIGGER:-PT15M",
        "END:VALARM",
        "END:VEVENT",
    ]
    lines.extend(ev)

lines.append("END:VCALENDAR")
ics = "\r\n".join(fold(l) for l in lines) + "\r\n"
with open("/home/claude/wc/FIFA_World_Cup_2026.ics", "w", encoding="utf-8") as f:
    f.write(ics)
print("events:", ics.count("BEGIN:VEVENT"))
print("bytes:", len(ics))
