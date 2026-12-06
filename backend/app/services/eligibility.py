
from app.db.models import Programme


DEFAULT_POLICY = {
    "category_relief": {
        "SC": 5,
        "ST": 5,
        "OBC-NCL": 5,
    },
    "scholarships": [
        {"minimum_percentage": 95, "percent": 50},
        {"minimum_percentage": 90, "percent": 25},
    ],
}


QUALIFICATION_ALIASES = {
    "10+2": "10+2",
    "class 12": "10+2",
    "class xii": "10+2",
    "12th": "10+2",
    "senior secondary": "10+2",
    "higher secondary": "10+2",
    "diploma": "diploma",
    "graduation": "graduation",
    "graduate": "graduation",
    "bachelor": "graduation",
    "bachelor's degree": "graduation",
    "postgraduation": "post_graduation",
    "post graduation": "post_graduation",
    "post_graduation": "post_graduation",
    "postgraduate": "post_graduation",
    "master's degree": "post_graduation",
    "equivalent": "equivalent",
    "recognized equivalent": "equivalent",
}


ENTRANCE_ALIASES = {
    "jee": "jee main",
    "jee main": "jee main",
    "auee": "auee",
    "university entrance": "university entrance",
    "university entrance test": "university entrance",
    "merit": "merit",
    "merit based": "merit",
    "merit-based": "merit",
}


def normalize_qualification(value):
    if value is None:
        return None

    normalized = " ".join(str(value).strip().casefold().split())

    if not normalized:
        return None

    return QUALIFICATION_ALIASES.get(
        normalized,
        normalized
    )


def normalize_entrance(value):
    if value is None:
        return None

    normalized = " ".join(str(value).strip().casefold().split())

    if normalized in {"", "none", "n/a", "not applicable"}:
        return None

    return ENTRANCE_ALIASES.get(
        normalized,
        normalized
    )


def qualification_requirement(programme):
    degree = (programme.degree or "").strip().casefold()

    if degree == "mba":
        return {
            "graduation",
            "post_graduation",
        }

    undergraduate_degrees = {
        "b.tech",
        "bca",
        "bba",
        "ba ll.b (hons)",
        "b.pharm",
        "bpt",
        "b.sc nursing",
        "b.sc (hons)",
        "b.des",
        "b.arch",
        "b.sc (hons) agriculture",
        "ba-jmc",
        "ba (hons)",
        "bhmct",
    }

    if degree in undergraduate_degrees:
        return {
            "10+2",
            "equivalent",
            "graduation",
            "post_graduation",
        }

    return None


def evaluate(
    programme: Programme,
    percentage: float,
    subjects: list[str],
    category: str,
    family_income=None,
    policy=None,
    *,
    qualification=None,
    entrance_exam=None,
):
    policy = policy or DEFAULT_POLICY

    required = {
        x.strip().casefold()
        for x in (programme.required_subjects or "").split("|")
        if x.strip()
    }

    supplied = {
        x.strip().casefold()
        for x in (subjects or [])
        if x.strip()
    }

    category_key = (category or "GEN").strip().upper()

    relief = float(
        policy.get("category_relief", {}).get(
            category_key,
            0
        )
    )

    min_pct = max(
        0,
        programme.min_percentage - relief
    )

    checks = [
        {
            "rule": "Minimum aggregate",
            "required": min_pct,
            "actual": percentage,
            "status": (
                "PASSED"
                if percentage >= min_pct
                else "FAILED"
            ),
        }
    ]

    if required:
        checks.append({
            "rule": "Mandatory subjects",
            "required": sorted(required),
            "actual": sorted(supplied),
            "status": (
                "PASSED"
                if required.issubset(supplied)
                else "FAILED"
            ),
        })

    # Academic qualification assessment

    normalized_qualification = normalize_qualification(
        qualification
    )

    accepted_qualifications = qualification_requirement(
        programme
    )

    if accepted_qualifications is None:
        qualification_status = "NOT_CONFIGURED"

    elif normalized_qualification is None:
        qualification_status = "NOT_PROVIDED"

    elif normalized_qualification == "equivalent":
        qualification_status = (
            "UNVERIFIED"
            if "equivalent" in accepted_qualifications
            else "FAILED"
        )

    elif normalized_qualification in accepted_qualifications:
        qualification_status = "PASSED"

    else:
        qualification_status = "FAILED"

    checks.append({
        "rule": "Academic qualification",
        "required": (
            sorted(accepted_qualifications)
            if accepted_qualifications is not None
            else "Not configured"
        ),
        "actual": normalized_qualification,
        "status": qualification_status,
    })

    # Entrance route assessment

    configured_routes = {
        normalize_entrance(route)
        for route in (programme.entrance or "").split("/")
        if normalize_entrance(route) is not None
    }

    supplied_entrance = normalize_entrance(
        entrance_exam
    )

    if not configured_routes:
        entrance_status = "NOT_CONFIGURED"

    elif supplied_entrance is None:
        entrance_status = "NOT_PROVIDED"

    elif supplied_entrance in configured_routes:
        entrance_status = "UNVERIFIED"

    else:
        entrance_status = "FAILED"

    checks.append({
        "rule": "Entrance examination route",
        "required": sorted(configured_routes),
        "actual": supplied_entrance,
        "status": entrance_status,
    })

    # Preliminary eligibility:
    # Missing or unverified evidence does not constitute
    # a confirmed failure or verified admission.

    eligible = not any(
        check["status"] == "FAILED"
        for check in checks
    )

    scholarship = 0

    if eligible:
        for tier in sorted(
            policy.get("scholarships", []),
            key=lambda x: float(
                x.get("minimum_percentage", 0)
            ),
            reverse=True,
        ):
            if percentage >= float(
                tier.get("minimum_percentage", 101)
            ):
                scholarship = int(
                    tier.get("percent", 0)
                )
                break

    payable = round(
        programme.fee_yearly
        * (100 - scholarship)
        / 100
    )

    return eligible, checks, scholarship, payable


def assessment_details(checks):
    qualification_status = "NOT_CONFIGURED"
    entrance_status = "NOT_CONFIGURED"
    warnings = []

    for check in checks:
        rule = check.get("rule")
        status = check.get("status")

        if rule == "Academic qualification":
            qualification_status = status

            if status == "NOT_PROVIDED":
                warnings.append(
                    "Academic qualification was not supplied. "
                    "This is a preliminary assessment only."
                )

            elif status == "UNVERIFIED":
                warnings.append(
                    "Qualification equivalence requires "
                    "documentary verification."
                )

            elif status == "NOT_CONFIGURED":
                warnings.append(
                    "Qualification requirements are not "
                    "configured for this programme."
                )

            elif status == "FAILED":
                warnings.append(
                    "The supplied qualification does not "
                    "meet the configured requirements."
                )

        elif rule == "Entrance examination route":
            entrance_status = status

            if status == "NOT_PROVIDED":
                warnings.append(
                    "Entrance examination information "
                    "was not supplied."
                )

            elif status == "UNVERIFIED":
                warnings.append(
                    "The supplied admission route matches "
                    "a configured route. Examination results "
                    "and supporting evidence remain unverified."
                )

            elif status == "FAILED":
                warnings.append(
                    "The supplied entrance examination "
                    "does not match a configured admission route."
                )

    failed = any(
        check.get("status") == "FAILED"
        for check in checks
    )

    assessment_status = (
        "INELIGIBLE"
        if failed
        else "PRELIMINARY"
    )

    return {
        "assessment_status": assessment_status,
        "qualification_status": qualification_status,
        "entrance_status": entrance_status,
        "warnings": warnings,
    }
