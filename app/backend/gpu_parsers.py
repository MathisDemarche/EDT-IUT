"""GPU and iCalendar response parsers."""

import quopri
import re
from datetime import datetime

from bs4 import BeautifulSoup

COURSE_NAMES = {
    "SYS1": "Systèmes d'exploitation",
    "DEV1": "Initiation au développement",
    "BD1": "Introduction aux bases de données",
    "WEB1": "Développement d'interfaces web",
    "GPO1": "Gestion de projet et des organisations",
    "ECO1": "Économie",
    "MD1": "Mathématiques discrètes",
    "COM1": "Communication",
    "ANG1": "Anglais",
    "SAE1.5": "Recueil de besoins",
    "SAE1.3": "Installation d'un poste pour le développement",
    "ACCOMP": "Accompagnement",
}


def parse_absences(html):
    soup = BeautifulSoup(html, "html.parser")
    details = []
    detail_date_pattern = re.compile(r"^\d{2}-\d{2}-\d{4}$")
    for row in soup.find_all("tr"):
        cells = [cell.get_text(" ", strip=True) for cell in row.find_all("td")]
        if len(cells) < 5 or not detail_date_pattern.match(cells[0]):
            continue
        times = extract_times(cells[1])
        if times:
            module = cells[3]
            details.append({
                "date": normalize_date(cells[0]),
                "start": normalize_satellys_time(times[0]),
                "end": normalize_satellys_time(times[1]),
                "type_cours": cells[2],
                "module": module,
                "ue": extract_ue(module),
                "cours": extract_course_name(module),
                "enseignant": cells[4],
            })

    absences = []
    date_pattern = re.compile(r"^\d{2}-\d{2}-\d{4}\s+\d{1,2}h\d{2}$")
    for row in soup.find_all("tr"):
        cells = [cell.get_text(" ", strip=True) for cell in row.find_all("td")]
        if len(cells) < 7 or not date_pattern.match(cells[0]):
            continue
        start_raw = extract_datetime_time(cells[0])
        end_raw = extract_datetime_time(cells[1])
        if not start_raw or not end_raw:
            continue
        start_time = normalize_satellys_time(start_raw)
        end_time = normalize_satellys_time(end_raw)
        date_key = normalize_date(cells[0][:10])
        detail = next(
            (
                item for item in details
                if item["date"] == date_key
                and item["start"] == start_time
                and item["end"] == end_time
            ),
            {},
        )
        absences.append({
                "debut": cells[0],
                "fin": cells[1],
                "date": format_absence_date(cells[0]),
                "heure_debut": start_time,
                "heure_fin": end_time,
                "duree": format_duration(start_time, end_time),
                "type_cours": detail.get("type_cours", ""),
                "module": detail.get("module", ""),
                "ue": detail.get("ue", ""),
                "cours": detail.get("cours", ""),
                "enseignant": detail.get("enseignant", ""),
                "absence": cells[2] == "X",
                "retard": cells[3] == "X",
                "justifiee": cells[4] == "X",
                "motif": cells[6] or "",
            })
    return absences
def extract_ue(module):
    match = re.search(r"\bUE\s*([A-Z0-9][A-Z0-9._ -]*)", module, re.IGNORECASE)
    if not match:
        return ""
    value = re.sub(r"\s+", " ", match.group(1)).strip(" -")
    return f"UE {value}" if value else ""
def extract_course_name(module):
    normalized = module.upper()
    for code, name in COURSE_NAMES.items():
        if re.search(rf"\b{re.escape(code)}\b", normalized):
            return name
    value = re.sub(r"^\s*UE\s*(?:S\d+\s*)?", "", module, flags=re.IGNORECASE)
    return value.strip(" -") or module
def extract_times(value):
    matches = re.findall(r"\b(\d{1,2})\s*h\s*(\d{2})\b", value, re.IGNORECASE)
    if len(matches) < 2:
        return None
    return (f"{int(matches[0][0]):02d}h{matches[0][1]}", f"{int(matches[1][0]):02d}h{matches[1][1]}")
def normalize_date(value):
    return re.sub(r"\s+", " ", value).strip()
def extract_datetime_time(value):
    match = re.search(r"\b\d{1,2}\s*h\s*\d{2}\b", value, re.IGNORECASE)
    return match.group(0) if match else ""
def normalize_satellys_time(value):
    match = re.search(r"(\d{1,2})\s*h\s*(\d{2})", value, re.IGNORECASE)
    return f"{int(match.group(1)):02d}:{match.group(2)}" if match else ""
def format_absence_date(value):
    date = datetime.strptime(value, "%d-%m-%Y %Hh%M")
    months = (
        "janvier", "février", "mars", "avril", "mai", "juin",
        "juillet", "août", "septembre", "octobre", "novembre", "décembre",
    )
    return f"{date.day:02d} {months[date.month - 1]} {date.year}"
def format_absence_time(value):
    return datetime.strptime(value, "%d-%m-%Y %Hh%M").strftime("%H:%M")
def format_duration(start, end):
    start_minutes = int(start[:2]) * 60 + int(start[3:])
    end_minutes = int(end[:2]) * 60 + int(end[3:])
    duration = max(0, end_minutes - start_minutes)
    return f"{duration // 60}h{duration % 60:02d}"
def parse_ical(calendar):
    text = calendar.decode("utf-8-sig", errors="replace")
    lines = re.sub(r"\r?\n[ \t]", "", text).splitlines()
    events = []
    current = None
    for line in lines:
        if line == "BEGIN:VEVENT":
            current = {}
            continue
        if line == "END:VEVENT":
            if current is not None:
                events.append(current)
            current = None
            continue
        if current is None or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.split(";", 1)[0]
        current[key] = unescape_ical(value)

    return [
        {
            "uid": event.get("UID", ""),
            "summary": event.get("SUMMARY", "Cours"),
            "location": event.get("LOCATION", "IUT"),
            "description": parse_description(event.get("DESCRIPTION", "")),
            "dtstart": event.get("DTSTART", ""),
            "dtend": event.get("DTEND", ""),
        }
        for event in events
    ]
def unescape_ical(value):
    return quopri.decodestring(value).decode("utf-8", errors="replace").replace(
        "\\n", "\n"
    ).replace("\\,", ",").replace("\\;", ";").replace("\\\\", "\\")
def parse_description(value):
    salle = re.search(r"Salle:(.*?)\s+Prof:", value)
    prof = re.search(r"Prof:(.*?)\s+Spe:", value)
    spe = re.search(r"Spe:(.*?)(?:\\{2,}|$)", value)
    return {
        "Salle": salle.group(1).strip() if salle else "",
        "Prof": prof.group(1).strip() if prof else "",
        "Spe": spe.group(1).strip() if spe else "",
    }
