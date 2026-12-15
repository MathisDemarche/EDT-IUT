"""Calypso authentication and HTTP integration."""

import base64
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

if __package__:
    from .config import CALYPSO_URL
    from .grades import build_notes_view
else:
    from config import CALYPSO_URL
    from grades import build_notes_view

def get_notes(username, password, selected_semester_id=""):
    if not username or not password:
        return {"authenticated": False, "message": "Identifiants Calypso obligatoires."}

    session = requests.Session()
    login_page = session.get(
        f"{CALYPSO_URL}/services/doAuth.php",
        timeout=(5, 15),
    )
    login_page.raise_for_status()
    form = BeautifulSoup(login_page.text, "html.parser").find("form")
    if form is None or not form.get("action"):
        raise RuntimeError("Formulaire CAS Calypso introuvable.")
    payload = {
        field.get("name"): field.get("value", "")
        for field in form.find_all("input")
        if field.get("name")
    }
    payload.update(username=username, password=password)
    authenticated_page = session.post(
        form["action"],
        data=payload,
        allow_redirects=True,
        timeout=(5, 15),
    )
    authenticated_page.raise_for_status()
    if "authentification.univ-lr.fr" in authenticated_page.url:
        return {
            "authenticated": False,
            "message": "Connexion Calypso refusée : identifiant ou mot de passe invalide.",
        }
    data = calypso_data(session, "dataPremièreConnexion")
    if data.get("redirect") or data.get("erreur"):
        return {
            "authenticated": False,
            "message": "Identifiant ou mot de passe Calypso invalide.",
        }

    semesters = data.get("semestres", [])
    available_semester_ids = {
        str(semester.get("formsemestre_id"))
        for semester in semesters
        if isinstance(semester, dict) and semester.get("formsemestre_id") is not None
    }
    requested_id = str(selected_semester_id or "").strip()
    semester_id = requested_id if requested_id in available_semester_ids else ""
    if not semester_id and semesters:
        semester_id = str(semesters[-1].get("formsemestre_id") or "")
    report = None
    if semester_id:
        report = calypso_data(session, f"relevéEtudiant&semestre={quote(semester_id, safe='')}")
    report_view = build_notes_view(report)
    if report_view is not None:
        report_view["student_avatar"] = get_calypso_avatar(session)
    return {
        "authenticated": True,
        "semesters": semesters,
        "selected_semester_id": semester_id,
        "report": report_view,
        "diagnostic": {
            "semesters_count": len(semesters),
            "report_received": report_view is not None,
            "data_keys": sorted(data.keys()),
            "report_keys": sorted(report.keys()) if isinstance(report, dict) else [],
        },
    }


def calypso_data(session, query):
    response = session.post(
        f"{CALYPSO_URL}/services/data.php?q={quote(query, safe='=&')}",
        headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"},
        timeout=(5, 15),
    )
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "").lower()
    if "json" not in content_type:
        if "authentification.univ-lr.fr" in response.url:
            raise RuntimeError(
                "La session Calypso a expiré. Reconnecte-toi avec tes identifiants universitaires."
            )
        raise RuntimeError(
            f"Calypso a renvoyé une réponse HTML au lieu de JSON (HTTP {response.status_code})."
        )
    try:
        return response.json()
    except ValueError as error:
        raise RuntimeError("Réponse JSON Calypso invalide.") from error


def get_calypso_avatar(session):
    response = session.get(
        f"{CALYPSO_URL}/services/data.php",
        params={"q": "getStudentPic"},
        timeout=(5, 15),
    )
    if not response.ok or not response.headers.get("Content-Type", "").lower().startswith("image/"):
        return ""
    content_type = response.headers["Content-Type"].split(";", 1)[0]
    return f"data:{content_type};base64,{base64.b64encode(response.content).decode('ascii')}"
