"""Local-only Izly client based on the public Zeru implementation.

Copyright (C) 2026 Yann Renard (original Zeru protocol flow).
This adapted integration is distributed under GNU GPL v3.0.
It talks to undocumented Izly SOAP/REST endpoints and is not affiliated with Izly.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
import secrets
import threading
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation
from urllib.parse import parse_qs, unquote, urlparse

import requests


SOAP_URL = "https://soap.izly.fr/Service.asmx"
REST_BASE = "https://rest.izly.fr/Service/PublicService.svc/rest/"
SERVICE_VERSION = "7.0"
CLIENT_TYPE = "PART"
SOAP_USER_AGENT = "ksoap2-android/2.6.0+"
SESSION_TTL = 8 * 60 * 60
HTTP_TIMEOUT = (5, 20)
_sessions: dict[str, "IzlySession"] = {}
_sessions_lock = threading.RLock()


class IzlyClientError(Exception):
    """A user-safe failure from the local Izly adapter."""


@dataclass
class IzlySession:
    identifier: str
    password: str
    identification: dict
    profile: dict
    created_at: float = field(default_factory=time.monotonic)
    lock: threading.RLock = field(default_factory=threading.RLock)
    balance: float = 0.0
    transactions: list[dict] = field(default_factory=list)
    updated_at: str = ""


def _xml_escape(value: str) -> str:
    return (value.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;"))


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].upper()


def _soap_logon(user: str, password: str | None = None, activation_code: str | None = None) -> dict[str, str]:
    pass_xml = (f"<password i:type=\"d:string\">{_xml_escape(password)}</password>"
                if password is not None else '<password i:null="true" />')
    activation_xml = (f"<actCode i:type=\"d:string\">{_xml_escape(activation_code)}</actCode>"
                      if activation_code is not None else "")
    body = f"""<?xml version="1.0" encoding="utf-8"?>
<v:Envelope xmlns:i="http://www.w3.org/2001/XMLSchema-instance"
 xmlns:d="http://www.w3.org/2001/XMLSchema"
 xmlns:c="http://schemas.xmlsoap.org/soap/encoding/"
 xmlns:v="http://schemas.xmlsoap.org/soap/envelope/">
 <v:Body><Logon xmlns="Service" id="o0" c:root="1">
  <version i:type="d:string">{SERVICE_VERSION}</version>
  <channel i:type="d:string">AIZ</channel><format i:type="d:string">T</format>
  <model i:type="d:string">A</model><language i:type="d:string">fr</language>
  <user i:type="d:string">{_xml_escape(user)}</user>{pass_xml}
  <smoneyClientType i:type="d:string">{CLIENT_TYPE}</smoneyClientType>
  <rooted i:type="d:string">0</rooted>{activation_xml}
 </Logon></v:Body></v:Envelope>"""
    try:
        response = requests.post(
            SOAP_URL,
            data=body.encode("utf-8"),
            headers={
                "Content-Type": "text/xml;charset=utf-8",
                "SOAPAction": "Service/Logon",
                "clientVersion": SERVICE_VERSION,
                "smoneyClientType": CLIENT_TYPE,
                "User-Agent": SOAP_USER_AGENT,
            },
            timeout=HTTP_TIMEOUT,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise IzlyClientError("Izly ne répond pas à la demande de connexion.") from exc

    try:
        envelope = ET.fromstring(response.content)
    except ET.ParseError as exc:
        raise IzlyClientError("Réponse Izly illisible.") from exc

    result_text = None
    message = None
    for node in envelope.iter():
        name = _local_name(node.tag)
        if name == "LOGONRESULT":
            result_text = "".join(node.itertext()).strip()
        elif name == "MSG":
            message = "".join(node.itertext()).strip()
    if not result_text:
        raise IzlyClientError(message or "Réponse de connexion Izly incomplète.")

    try:
        result_xml = ET.fromstring(result_text)
    except ET.ParseError:
        # Some SOAP stacks return another escaped XML layer.
        try:
            result_xml = ET.fromstring(
                result_text.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
            )
        except ET.ParseError as exc:
            raise IzlyClientError("Données de compte Izly illisibles.") from exc

    values: dict[str, str] = {}
    for node in result_xml.iter():
        name = _local_name(node.tag)
        if node.text and node.text.strip():
            values[name] = node.text.strip()
    return values


def begin_login(identifier: str, password: str) -> dict:
    identifier = identifier.strip()
    if not identifier or not password:
        raise IzlyClientError("Saisis ton identifiant et ton code secret Izly.")
    result = _soap_logon(identifier, password=password)
    if not result.get("UID") or not result.get("SALT"):
        raise IzlyClientError("Izly n’a pas validé la connexion. Vérifie tes identifiants.")
    return {
        "activationRequired": True,
        "message": "Izly a envoyé un lien d’activation par SMS ou e-mail. Colle ce lien ci-dessous.",
    }


def _activation_parts(link: str) -> tuple[str, str]:
    parsed = urlparse(link.strip())
    if parsed.scheme.lower() == "https":
        host = (parsed.hostname or "").lower()
        if host != "izly.fr" and not host.endswith(".izly.fr"):
            raise IzlyClientError("Le lien doit provenir du domaine officiel izly.fr.")
        try:
            response = requests.get(link.strip(), allow_redirects=False, timeout=HTTP_TIMEOUT)
        except requests.RequestException as exc:
            raise IzlyClientError("Impossible de lire le lien d’activation Izly.") from exc
        location = response.headers.get("Location")
        if location:
            parsed = urlparse(location)
    elif parsed.scheme.lower() != "izly":
        raise IzlyClientError("Colle le lien d’activation officiel reçu d’Izly.")

    path_parts = [unquote(part) for part in parsed.path.split("/") if part]
    if parsed.netloc:
        path_parts.insert(0, unquote(parsed.netloc))
    if len(path_parts) >= 2:
        return path_parts[-2], path_parts[-1]

    query = parse_qs(parsed.query)
    user = (query.get("user") or query.get("identifier") or [None])[0]
    code = (query.get("actCode") or query.get("code") or [None])[0]
    if user and code:
        return user, code
    raise IzlyClientError("Le lien ne contient pas les informations d’activation attendues.")


def _number(value) -> float:
    if isinstance(value, dict):
        value = value.get("BAL", value.get("UP", 0))
    try:
        return float(Decimal(str(value).replace(",", ".")))
    except (InvalidOperation, ValueError, TypeError):
        return 0.0


def _create_session(identifier: str, password: str, activation_link: str) -> tuple[str, dict]:
    activation_user, activation_code = _activation_parts(activation_link)
    if not activation_user:
        activation_user = identifier.strip()
    result = _soap_logon(activation_user, activation_code=activation_code)

    required = ("ACCESS_TOKEN", "REFRESH_TOKEN", "SID", "USER_ID")
    if any(not result.get(key) for key in required):
        raise IzlyClientError("Izly n’a pas activé la session. Vérifie le lien reçu.")

    identification = {
        "accessToken": result["ACCESS_TOKEN"],
        "refreshToken": result["REFRESH_TOKEN"],
        "sessionID": result["SID"],
        "userID": result["USER_ID"],
        "identifier": result.get("ALIAS") or result.get("UID") or activation_user,
        "seed": result.get("SEED", ""),
        "counter": 0,
    }
    profile = {
        "firstName": result.get("FNAME", ""),
        "lastName": result.get("LNAME", ""),
        "email": result.get("EMAIL", ""),
        "identifier": identification["identifier"],
    }
    state = IzlySession(
        identifier=identifier.strip(),
        password=password,
        identification=identification,
        profile=profile,
        balance=_number(result.get("UP", result.get("BALANCE", 0))),
    )
    handle = secrets.token_urlsafe(32)
    with _sessions_lock:
        _prune_sessions()
        _sessions[handle] = state
    return handle, {
        "profile": profile,
        "balance": state.balance,
        "transactions": [],
        "updatedAt": "",
    }


def _prune_sessions() -> None:
    now = time.monotonic()
    expired = [key for key, value in _sessions.items() if now - value.created_at > SESSION_TTL]
    for key in expired:
        _sessions.pop(key, None)


def _get_session(handle: str) -> IzlySession:
    with _sessions_lock:
        _prune_sessions()
        session = _sessions.get(handle)
    if session is None:
        raise IzlyClientError("La session Izly locale a expiré. Reconnecte-toi.")
    return session


def _headers(identification: dict, version: str = "2.0") -> dict[str, str]:
    return {
        "Authorization": f"Bearer {identification['accessToken']}",
        "channel": "AIZ",
        "clientVersion": SERVICE_VERSION,
        "format": "T",
        "language": "fr",
        "model": "A",
        "sessionId": identification["sessionID"],
        "smoneyClientType": CLIENT_TYPE,
        "userId": identification["identifier"],
        "version": version,
        "User-Agent": SOAP_USER_AGENT,
    }


def _fetch_balance(identification: dict) -> float:
    url = REST_BASE + "IsSessionValid"
    try:
        response = requests.post(
            url,
            json={"sessionId": identification["sessionID"]},
            headers={**_headers(identification, "1.0"), "Content-Type": "application/json"},
            timeout=HTTP_TIMEOUT,
        )
        if response.status_code in (401, 403):
            raise IzlyClientError("Session Izly expirée.")
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise IzlyClientError("Impossible de récupérer le solde Izly.") from exc
    except (ValueError, json.JSONDecodeError) as exc:
        raise IzlyClientError("Réponse du solde Izly illisible.") from exc

    result = payload.get("IsSessionValidResult", {})
    if not isinstance(result, dict):
        raise IzlyClientError("Réponse du solde Izly incomplète.")
    up = result.get("UP")
    if isinstance(up, dict) and "BAL" in up:
        return _number(up["BAL"])
    if isinstance(up, (str, int, float)):
        return _number(up)
    if "BALANCE" in result:
        return _number(result["BALANCE"])
    raise IzlyClientError("Le solde n’est pas présent dans la réponse Izly.")


def _timestamp(raw: str) -> float:
    match = re.match(r"/Date\((-?\d+)", raw or "")
    return int(match.group(1)) / 1000 if match else 0.0


def _format_date(raw: str) -> str:
    stamp = _timestamp(raw)
    if stamp:
        return datetime.fromtimestamp(stamp).astimezone().strftime("%d/%m/%Y %H:%M")
    return raw or ""


def _fetch_operations(identification: dict, group: int, limit: int = 100) -> list[dict]:
    try:
        response = requests.get(
            REST_BASE + "GetHomePageOperations",
            params={"transactionGroup": group, "top": limit},
            headers=_headers(identification),
            timeout=HTTP_TIMEOUT,
        )
        if response.status_code in (401, 403):
            raise IzlyClientError("Session Izly expirée.")
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise IzlyClientError("Impossible de récupérer l’historique Izly.") from exc
    except (ValueError, json.JSONDecodeError) as exc:
        raise IzlyClientError("Réponse de l’historique Izly illisible.") from exc

    result = payload.get("GetHomePageOperationsResult", {})
    rows = result.get("Result", []) if isinstance(result, dict) else []
    if not isinstance(rows, list):
        raise IzlyClientError("Format d’historique Izly inattendu.")

    transactions = []
    for operation in rows:
        if not isinstance(operation, dict):
            continue
        identifier = operation.get("Id")
        amount = _number(operation.get("Amount", 0))
        is_credit = operation.get("IsCredit", False)
        raw_date = str(operation.get("Date", ""))
        transactions.append({
            "id": str(identifier if identifier is not None else f"{group}-{len(transactions)}"),
            "date": _format_date(raw_date),
            "label": str(operation.get("Message") or (
                "Paiement" if group == 0 else "Rechargement" if group == 1 else "Virement"
            )),
            "amount": amount if is_credit else -amount,
            "group": group,
            "timestamp": _timestamp(raw_date),
        })
    return transactions


def _refresh_session(state: IzlySession) -> None:
    identification = state.identification
    seed = identification.get("seed")
    if not seed:
        raise IzlyClientError("Izly ne permet pas de renouveler cette session automatiquement.")

    counter = int(identification.get("counter", 0))
    try:
        key = base64.b64decode(seed, validate=True)
    except (ValueError, TypeError) as exc:
        raise IzlyClientError("La clé OTP de la session Izly est invalide.") from exc
    packed = "".join(chr((counter >> shift) & 0xFF) for shift in range(56, -1, -8))
    message = packed.encode("utf-8")
    otp = base64.urlsafe_b64encode(hmac.new(key, message, hashlib.sha1).digest()).decode("ascii").rstrip("=")
    headers = {
        **_headers(identification),
        "Content-Type": "application/x-www-form-urlencoded",
        "passOTP": state.password + otp,
        "password": state.password,
    }
    identification["counter"] = counter + 1
    try:
        response = requests.post(REST_BASE + "LogonLight", headers=headers, timeout=HTTP_TIMEOUT)
        if response.status_code in (401, 403):
            raise IzlyClientError("Izly a refusé le renouvellement de session.")
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        raise IzlyClientError("Impossible de renouveler la session Izly.") from exc
    except (ValueError, json.JSONDecodeError) as exc:
        raise IzlyClientError("Réponse de renouvellement Izly illisible.") from exc

    if isinstance(payload.get("Code"), int):
        raise IzlyClientError(str(payload.get("ErrorMessage") or "La session Izly ne peut pas être renouvelée. Reconnecte-toi."))
    result = (payload.get("LogonLightResult") or {}).get("Result")
    if not isinstance(result, dict):
        raise IzlyClientError("Izly n’a pas renouvelé la session.")
    identification["sessionID"] = result.get("SessionId") or identification["sessionID"]
    tokens = result.get("Tokens") or {}
    identification["accessToken"] = tokens.get("AccessToken") or identification["accessToken"]
    identification["refreshToken"] = tokens.get("RefreshToken") or identification["refreshToken"]


def sync_session(handle: str) -> dict:
    state = _get_session(handle)
    with state.lock:
        try:
            balance = _fetch_balance(state.identification)
            groups = [_fetch_operations(state.identification, group) for group in (0, 1, 2)]
        except IzlyClientError as first_error:
            if "expirée" not in str(first_error).lower() and "session" not in str(first_error).lower():
                raise
            _refresh_session(state)
            balance = _fetch_balance(state.identification)
            groups = [_fetch_operations(state.identification, group) for group in (0, 1, 2)]

        by_id = {}
        for group in groups:
            for transaction in group:
                by_id[transaction["id"]] = transaction
        state.balance = balance
        state.transactions = sorted(
            by_id.values(), key=lambda item: item["timestamp"], reverse=True
        )
        state.updated_at = datetime.now().astimezone().isoformat(timespec="seconds")
        return {
            "profile": state.profile,
            "balance": state.balance,
            "transactions": state.transactions,
            "updatedAt": state.updated_at,
        }


def logout_session(handle: str) -> bool:
    with _sessions_lock:
        return _sessions.pop(handle, None) is not None


def start_session(identifier: str, password: str, activation_link: str) -> tuple[str, dict]:
    if not identifier.strip() or not password:
        raise IzlyClientError("Saisis ton identifiant et ton code secret Izly.")
    if not activation_link.strip():
        raise IzlyClientError("Colle le lien d’activation reçu d’Izly.")
    return _create_session(identifier, password, activation_link)
