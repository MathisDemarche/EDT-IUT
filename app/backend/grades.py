"""Calypso grade normalization and report shaping."""


def build_notes_view(report):
    if not isinstance(report, dict) or "relevé" not in report:
        return None
    releve = report["relevé"]
    raw_ues = releve.get("ues") or {}
    if not isinstance(raw_ues, dict):
        raw_ues = {}

    def normalize_alias(value):
        if value is None or isinstance(value, (dict, list, tuple)):
            return ""
        return str(value).strip().casefold()

    def aliases(value):
        if isinstance(value, dict):
            found = set()
            for key in ("code", "code_ue", "ue_code", "id", "ue_id", "id_ue", "formsemestre_ue_id", "id_formsemestre_ue", "acronyme", "numero", "titre", "title", "resource_id", "module_id"):
                if key in value:
                    alias = normalize_alias(value.get(key))
                    if alias:
                        found.add(alias)
            return found
        if isinstance(value, (list, tuple, set)):
            found = set()
            for child in value:
                found.update(aliases(child))
            return found
        alias = normalize_alias(value)
        return {alias} if alias else set()

    ue_aliases = {}
    ues = []
    for code, raw_item in raw_ues.items():
        item = raw_item if isinstance(raw_item, dict) else {}
        ue_identity = {normalize_alias(code)} | aliases(item)
        ue_identity.discard("")
        for alias in ue_identity:
            ue_aliases[alias] = str(code)
        ects = item.get("ECTS") or item.get("ects") or {}
        if not isinstance(ects, dict):
            ects = {}
        raw_average = item.get("moyenne")
        average = raw_average.get("value") if isinstance(raw_average, dict) else raw_average
        module_summaries = {}
        for group_name in ("ressources", "saes"):
            raw_modules = item.get(group_name) or {}
            if not isinstance(raw_modules, dict):
                continue
            for module_code, raw_summary in raw_modules.items():
                summary = raw_summary if isinstance(raw_summary, dict) else {}
                module_average = summary.get("moyenne")
                if isinstance(module_average, dict):
                    module_average = module_average.get("value")
                module_summaries[normalize_alias(module_code)] = {
                    "average": module_average,
                    "coefficient": summary.get("coef"),
                }
        raw_rank = item.get("rang") or item.get("rank")
        if isinstance(raw_rank, dict):
            ue_rank = raw_rank.get("value", raw_rank.get("rang"))
            ue_rank_total = raw_rank.get("total")
        elif raw_rank not in (None, ""):
            ue_rank = raw_rank
            ue_rank_total = None
        elif isinstance(raw_average, dict):
            ue_rank = raw_average.get("rang")
            ue_rank_total = raw_average.get("total")
        else:
            ue_rank = None
            ue_rank_total = None
        raw_bonus = item.get("bonus") or item.get("bonus_malus") or 0
        raw_malus = item.get("malus") or 0
        if isinstance(raw_bonus, dict):
            raw_bonus = raw_bonus.get("value", raw_bonus.get("bonus", 0))
        if isinstance(raw_malus, dict):
            raw_malus = raw_malus.get("value", raw_malus.get("malus", 0))
        ues.append({
            "code": str(code),
            "title": item.get("titre") or item.get("title") or str(code),
            "average": average,
            "average_source": "calypso" if parse_grade(average) is not None else "estimated",
            "rank": ue_rank,
            "rank_total": ue_rank_total,
            "bonus": raw_bonus,
            "malus": raw_malus,
            "coefficient": next((item.get(key) for key in ("coefficient", "coef", "poids") if isinstance(item.get(key), (int, float, str)) and item.get(key) not in (None, "")), None),
            "ects": ects.get("acquis", ects.get("acquired")),
            "ects_total": ects.get("total"),
            "subjects": [],
            "_module_summaries": module_summaries,
            "_raw": item,
        })

    subjects = []
    evaluation_count = 0
    for group_name in ("ressources", "saes"):
        raw_subjects = releve.get(group_name) or {}
        if not isinstance(raw_subjects, dict):
            continue
        for code, raw_item in raw_subjects.items():
            item = raw_item if isinstance(raw_item, dict) else {}
            raw_evaluations = item.get("evaluations") or []
            if not isinstance(raw_evaluations, list):
                raw_evaluations = []
            evaluations = []
            weighted_points = 0.0
            graded_coefficient = 0.0
            related_ue_codes = set()
            subject_ue_coefficients = {}
            ue_weighted_points = {}
            ue_graded_coefficients = {}
            for raw_evaluation in raw_evaluations:
                evaluation = raw_evaluation if isinstance(raw_evaluation, dict) else {}
                note = evaluation.get("note") or {}
                if not isinstance(note, dict):
                    note = {"value": note}
                value = note.get("value")
                coefficient = evaluation.get("coef")
                evaluation_weights = evaluation.get("poids") or {}
                try:
                    numeric_coefficient = float(str(coefficient if coefficient not in (None, "") else "1").replace(",", "."))
                except (TypeError, ValueError):
                    numeric_coefficient = 1.0
                if isinstance(evaluation_weights, dict):
                    for raw_ue_code, raw_weight in evaluation_weights.items():
                        weight = parse_grade(raw_weight)
                        ue_code = ue_aliases.get(normalize_alias(raw_ue_code))
                        if ue_code and weight is not None and weight > 0:
                            related_ue_codes.add(ue_code)
                            ue_coefficient = max(numeric_coefficient, 0) * weight
                            subject_ue_coefficients[ue_code] = subject_ue_coefficients.get(ue_code, 0.0) + ue_coefficient
                            grade = parse_grade(value)
                            if grade is not None and ue_coefficient > 0:
                                ue_weighted_points[ue_code] = ue_weighted_points.get(ue_code, 0.0) + grade * ue_coefficient
                                ue_graded_coefficients[ue_code] = ue_graded_coefficients.get(ue_code, 0.0) + ue_coefficient
                grade = parse_grade(value)
                if grade is not None and numeric_coefficient > 0:
                    weighted_points += grade * numeric_coefficient
                    graded_coefficient += numeric_coefficient
                evaluations.append({
                    "description": evaluation.get("description") or evaluation.get("titre") or "Évaluation",
                    "value": value,
                    "coefficient": coefficient,
                    "date": evaluation.get("date") or evaluation.get("date_debut") or "",
                })
            evaluation_count += len(evaluations)
            estimated_average = f"{weighted_points / graded_coefficient:.2f}" if graded_coefficient else None
            raw_official_average = item.get("moyenne")
            if isinstance(raw_official_average, dict):
                raw_official_average = raw_official_average.get("value")
            official_average = raw_official_average if parse_grade(raw_official_average) is not None else None
            average = official_average if official_average is not None else estimated_average

            relation_aliases = set()
            for relation_key in ("ue_code", "code_ue", "ue_id", "id_ue", "formsemestre_ue_id", "id_formsemestre_ue", "unite_enseignement", "unite", "ue"):
                if relation_key in item:
                    relation_aliases.update(aliases(item[relation_key]))
            related_ue_codes.update(ue_aliases[alias] for alias in relation_aliases if alias in ue_aliases)
            subject_identity = {normalize_alias(code)} | aliases(item)
            subject_identity.discard("")
            for ue in ues:
                reverse_links = set()
                for relation_key in ("ressources", "resource_ids", "saes", "sae", "subjects", "modules", "matieres", "matières", "elements"):
                    if relation_key in ue["_raw"]:
                        reverse_links.update(aliases(ue["_raw"][relation_key]))
                if subject_identity & reverse_links:
                    related_ue_codes.add(ue["code"])
            official_ue_summaries = {}
            for ue in ues:
                for module_alias, summary in ue["_module_summaries"].items():
                    if module_alias in subject_identity:
                        related_ue_codes.add(ue["code"])
                        official_ue_summaries[ue["code"]] = summary
            linked_ue_codes = [ue["code"] for ue in ues if ue["code"] in related_ue_codes]
            ue_coefficients = {}
            ue_averages = {}
            ue_average_sources = {}
            for ue_code in linked_ue_codes:
                summary = official_ue_summaries.get(ue_code) or {}
                coefficient = parse_grade(summary.get("coefficient"))
                if coefficient is not None and coefficient > 0:
                    ue_coefficients[ue_code] = f"{coefficient:g}"
                elif subject_ue_coefficients.get(ue_code, 0) > 0:
                    ue_coefficients[ue_code] = f"{subject_ue_coefficients[ue_code]:g}"
                summary_average = summary.get("average")
                if parse_grade(summary_average) is not None:
                    ue_averages[ue_code] = str(summary_average)
                    ue_average_sources[ue_code] = "calypso"
                elif ue_graded_coefficients.get(ue_code, 0) > 0:
                    ue_averages[ue_code] = f"{ue_weighted_points[ue_code] / ue_graded_coefficients[ue_code]:.2f}"
                    ue_average_sources[ue_code] = "estimated"
            subject = {
                "code": str(code),
                "title": item.get("titre") or item.get("title") or str(code),
                "category": "SAÉ" if group_name == "saes" else "Ressource",
                "average": average,
                "official_average": official_average,
                "estimated_average": estimated_average,
                "average_source": "calypso" if official_average is not None else "estimated",
                "graded_coefficient": f"{graded_coefficient:g}" if graded_coefficient else None,
                "weighted_points": f"{weighted_points:.6f}" if graded_coefficient else "0",
                "graded_evaluations_count": sum(1 for evaluation in evaluations if parse_grade(evaluation["value"]) is not None),
                "evaluations": evaluations,
                "ue_codes": linked_ue_codes,
                "ue_coefficients": ue_coefficients,
                "ue_averages": ue_averages,
                "ue_average_sources": ue_average_sources,
                "ue_code": linked_ue_codes[0] if len(linked_ue_codes) == 1 else None,
            }
            subjects.append(subject)
            for ue in ues:
                if ue["code"] in linked_ue_codes:
                    ue["subjects"].append(subject)

    for ue in ues:
        if parse_grade(ue["average"]) is None:
            ue_subjects = [subject for subject in ue["subjects"] if parse_grade(subject.get("ue_averages", {}).get(ue["code"])) is not None]
            ue["average"] = weighted_average(
                (subject["ue_averages"][ue["code"]], subject.get("ue_coefficients", {}).get(ue["code"]))
                for subject in ue_subjects
            )
            if ue_subjects and all(subject.get("ue_average_sources", {}).get(ue["code"]) == "calypso" for subject in ue_subjects):
                ue["average_source"] = "calypso"
        ue.pop("_raw", None)
        ue.pop("_module_summaries", None)
    semester = releve.get("semestre") or {}
    graded_ues = [ue for ue in ues if parse_grade(ue["average"]) is not None]
    missing_ues = [ue for ue in ues if parse_grade(ue["average"]) is None]
    below_8_ues = [ue for ue in graded_ues if parse_grade(ue["average"]) < 8]
    compensable_ues = [ue for ue in graded_ues if 8 <= parse_grade(ue["average"]) < 10]
    estimated_average = weighted_average((ue["average"], ue["ects_total"] or 1) for ue in graded_ues)
    official_average = (semester.get("notes") or {}).get("value")
    progression_status = "not_met" if below_8_ues or len(compensable_ues) > 2 else "pending" if missing_ues else "met"
    rank = semester.get("rang") or {}
    acquired_values = [parse_grade(ue["ects"]) for ue in ues if ue.get("ects") not in (None, "")]
    total_values = [parse_grade(ue["ects_total"]) for ue in ues if ue.get("ects_total") not in (None, "")]
    ects_acquired = sum(value for value in acquired_values if value is not None) if acquired_values else None
    ects_total = sum(value for value in total_values if value is not None) if total_values else None
    return {
        "date": releve.get("date"),
        "published": releve.get("publie"),
        "formation": (releve.get("formation") or {}).get("titre"),
        "student_name": (releve.get("etudiant") or {}).get("nomprenom"),
        "student_photo_url": (releve.get("etudiant") or {}).get("photo_url"),
        "general_average": estimated_average,
        "estimated_average": estimated_average,
        "official_average": official_average,
        "graded_ue_count": len(graded_ues),
        "rank": rank.get("value"),
        "rank_total": rank.get("total"),
        "progression_status": progression_status,
        "failed_ues": [ue["code"] for ue in below_8_ues] + ([ue["code"] for ue in compensable_ues] if len(compensable_ues) > 2 else []),
        "below_8_ues": [ue["code"] for ue in below_8_ues],
        "compensable_ues": [ue["code"] for ue in compensable_ues],
        "compensation_limit": 2,
        "missing_ues": [ue["code"] for ue in missing_ues],
        "ects_acquired": f"{ects_acquired:g}" if ects_acquired is not None else None,
        "ects_total": f"{ects_total:g}" if ects_total is not None else None,
        "evaluations_count": evaluation_count,
        "subjects": subjects,
        "unassigned_subjects": [subject["code"] for subject in subjects if not subject["ue_codes"]],
        "ues": ues,
    }


def parse_grade(value):
    if value in (None, "", "~"):
        return None
    try:
        return float(str(value).replace(",", "."))
    except ValueError:
        return None


def weighted_average(values):
    total = 0.0
    weights = 0.0
    for value, weight in values:
        grade = parse_grade(value)
        if grade is None:
            continue
        try:
            numeric_weight = float(str(weight or "1").replace(",", "."))
        except ValueError:
            numeric_weight = 1.0
        if numeric_weight <= 0:
            continue
        total += grade * numeric_weight
        weights += numeric_weight
    return f"{total / weights:.2f}" if weights else None
