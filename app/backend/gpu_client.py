"""GPU authentication, student profile and absence integration."""

import hashlib
import re
import threading
import time

import requests
from bs4 import BeautifulSoup

if __package__:
    from .config import (
        GPU_ABSENCES_URL,
        GPU_EDT_URL,
        GPU_LOGIN_URL,
        GPU_SESSION_TTL,
        MAX_GPU_SESSIONS,
    )
    from .gpu_parsers import parse_absences
else:
    from config import (
        GPU_ABSENCES_URL,
        GPU_EDT_URL,
        GPU_LOGIN_URL,
        GPU_SESSION_TTL,
        MAX_GPU_SESSIONS,
    )
    from gpu_parsers import parse_absences

session_cache = {}
session_cache_lock = threading.Lock()


def get_session(student_number, password):
    cache_key = (student_number, hashlib.sha256(password.encode("utf-8")).digest())
    now = time.monotonic()
    with session_cache_lock:
        expired = [key for key, value in session_cache.items() if now - value[0] >= GPU_SESSION_TTL]
        for key in expired:
            session_cache.pop(key)[1].close()
        cached = session_cache.get(cache_key)
        if cached and now - cached[0] < GPU_SESSION_TTL:
            return cached[1], cached[2], cached[3]

    session = requests.Session()
    payload = {
        "util": student_number,
        "acct_pass": password,
        "modeconnect": "connect",
    }
    login_response = session.post(GPU_LOGIN_URL, data=payload, timeout=(5, 15))
    login_response.raise_for_status()
    login_soup = BeautifulSoup(login_response.text, "html.parser")
    login_form = login_soup.find("input", {"name": "acct_pass"})
    if "sat/index.php" in login_response.url and login_form is not None:
        raise RuntimeError("Identifiant ou mot de passe Satellys invalide.")

    page_response = session.get(
        GPU_EDT_URL,
        params={"page_param": "fpetudiant.php"},
        timeout=(5, 15),
    )
    page_response.raise_for_status()
    page_soup = BeautifulSoup(page_response.text, "html.parser")
    if page_soup.find("input", {"name": "acct_pass"}) is not None:
        raise RuntimeError("La connexion Satellys a expiré ou a été refusée.")
    with session_cache_lock:
        if cache_key not in session_cache and len(session_cache) >= MAX_GPU_SESSIONS:
            oldest_key = next(iter(session_cache))
            session_cache.pop(oldest_key)[1].close()
        profile = parse_gpu_profile(page_response.text)
        session_cache[cache_key] = (now, session, threading.Lock(), profile)
        return session, session_cache[cache_key][2], profile


def parse_gpu_profile(html):
    """Extract the student name and tutorial group exposed by GPU when present."""
    soup = BeautifulSoup(html, "html.parser")

    def clean(value):
        return re.sub(r"\s+", " ", str(value or "")).strip(" :-–—")

    def acceptable(value, maximum=80):
        value = clean(value)
        return value if 1 < len(value) <= maximum else ""

    profile = {"name": "", "studentClass": ""}
    visible_text = clean(soup.get_text(" ", strip=True))

    # GPU identifies the current student and groups in a compact block such as:
    # "237624 DEMARCHE Mathis" and "PromoS1 - S1_C - S1_C2".
    gpu_student = soup.find("input", {"name": "etudiant"})
    if gpu_student:
        student_container = gpu_student.parent
        student_text = clean(student_container.get_text(" ", strip=True)) if student_container else ""
        name_match = re.search(
            r"\b\d{4,}\s+([A-ZÀ-ÖØ-Ý][A-ZÀ-ÖØ-Ý'’\-]+\s+[A-ZÀ-ÖØ-Ý][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+)\b",
            student_text,
        )
        if name_match:
            profile["name"] = acceptable(name_match.group(1))

    group_text_match = re.search(r"\binscrit\s+dans\s+les\s+groupes?\b[^:]*:\s*(.+)", visible_text, re.IGNORECASE)
    if group_text_match:
        group_codes = re.findall(r"\bS\d+_([A-Z]+\d*)\b", group_text_match.group(1), re.IGNORECASE)
        numbered_groups = [code.upper() for code in group_codes if re.search(r"\d", code)]
        if numbered_groups:
            profile["studentClass"] = numbered_groups[-1]

    selectors = (
        "[name*='classe' i]", "[id*='classe' i]", "[name*='groupe' i]", "[id*='groupe' i]",
        "[class*='classe' i]", "[class*='groupe' i]",
    )
    if not profile["studentClass"]:
        for selector in selectors:
            for element in soup.select(selector):
                value = acceptable(element.get("value") or element.get("data-value") or element.get_text(" ", strip=True), 40)
                if value and not re.search(r"^(classe|groupe|promotion)$", value, re.IGNORECASE):
                    profile["studentClass"] = value
                    break
            if profile["studentClass"]:
                break

    if not profile["studentClass"]:
        class_match = re.search(
            r"\b(?:classe|groupes?(?:\s+(?:TD|TP))?|promotion|promo)\s*(?:[:=\-]|est)\s*([A-Z]{1,5}\d{1,4}[A-Z]?)\b",
            visible_text,
            re.IGNORECASE,
        )
        if class_match:
            candidate = acceptable(class_match.group(1), 40)
            if candidate:
                profile["studentClass"] = candidate

    name_selectors = (
        "[name='nomprenom' i]", "[id='nomprenom' i]", "[name='studentname' i]",
        ".nom", ".student-name", "[data-student-name]",
    )
    if not profile["name"]:
        for selector in name_selectors:
            for element in soup.select(selector):
                value = acceptable(element.get("value") or element.get("data-value") or element.get_text(" ", strip=True))
                if value and not re.search(r"^(nom|prénom|étudiant)$", value, re.IGNORECASE):
                    profile["name"] = value
                    break
            if profile["name"]:
                break

    if not profile["name"]:
        name_match = re.search(
            r"\b(?:bonjour|bienvenue|étudiant(?:e)?|nom(?:\s+de\s+l['’]étudiant)?)\s*[:,-]?\s*([A-ZÀ-ÖØ-Ý][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+(?:\s+[A-ZÀ-ÖØ-Ý][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+){1,3})",
            visible_text,
            re.IGNORECASE,
        )
        if name_match:
            profile["name"] = acceptable(name_match.group(1))

    return {key: value for key, value in profile.items() if value}


def get_absences(student_number, password):
    session, session_lock, _ = get_session(student_number, password)
    with session_lock:
        page = session.get(
            GPU_EDT_URL,
            params={"page_param": "fpetudiant.php"},
            timeout=(5, 10),
        )
        page.raise_for_status()
        soup = BeautifulSoup(page.text, "html.parser")
        form = soup.find("form", {"name": "entryform"})
        if form is None:
            raise RuntimeError("Formulaire des absences introuvable.")
        payload = {
            field.get("name"): field.get("value", "")
            for field in form.find_all("input")
            if field.get("name")
        }
        payload.update(onglet_actif="2", mode="select", etudiant=student_number)
        absence_page = session.post(
            GPU_ABSENCES_URL,
            data=payload,
            timeout=(5, 10),
        )
        absence_page.raise_for_status()
    return parse_absences(absence_page.text)
