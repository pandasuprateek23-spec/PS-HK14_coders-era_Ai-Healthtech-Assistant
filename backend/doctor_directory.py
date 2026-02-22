"""
Simple doctor directory and disease verification helpers.
This provides a canonical list of known conditions and the assigned doctor
for each condition. Used for input validation and attaching doctor details
to generated reports.
"""
from typing import List, Dict, Tuple


# Minimal canonical disease catalog (expandable)
Disease_CATALOG = {
    "diabetes": {
        "name": "Dr. Priya Singh",
        "specialization": "Endocrinologist",
        "contact": "priya.singh@health.org"
    },
    "hypertension": {
        "name": "Dr. Mark Patel",
        "specialization": "Cardiologist",
        "contact": "mark.patel@health.org"
    },
    "heart disease": {
        "name": "Dr. Laura Chen",
        "specialization": "Cardiologist",
        "contact": "laura.chen@health.org"
    },
    "asthma": {
        "name": "Dr. Omar Khan",
        "specialization": "Pulmonologist",
        "contact": "omar.khan@health.org"
    },
    "kidney disease": {
        "name": "Dr. Aisha Gomez",
        "specialization": "Nephrologist",
        "contact": "aisha.gomez@health.org"
    },
    "arthritis": {
        "name": "Dr. Elena Rossi",
        "specialization": "Rheumatologist",
        "contact": "elena.rossi@health.org"
    }
}

# Add more common conditions so UI can map user-provided free-text
# to a specialist. This list can be expanded or loaded from a DB later.
Disease_CATALOG.update({
    "cold": {
        "name": "Dr. Samuel Brooks",
        "specialization": "General Practitioner",
        "contact": "samuel.brooks@health.org"
    },
    "common cold": {
        "name": "Dr. Samuel Brooks",
        "specialization": "General Practitioner",
        "contact": "samuel.brooks@health.org"
    },
    "flu": {
        "name": "Dr. Nina Alvarez",
        "specialization": "Infectious Disease",
        "contact": "nina.alvarez@health.org"
    },
    "covid": {
        "name": "Dr. Nina Alvarez",
        "specialization": "Infectious Disease",
        "contact": "nina.alvarez@health.org"
    },
    "cancer": {
        "name": "Dr. Michael Reed",
        "specialization": "Oncologist",
        "contact": "michael.reed@health.org"
    },
    "bronchitis": {
        "name": "Dr. Omar Khan",
        "specialization": "Pulmonologist",
        "contact": "omar.khan@health.org"
    },
    "pneumonia": {
        "name": "Dr. Omar Khan",
        "specialization": "Pulmonologist",
        "contact": "omar.khan@health.org"
    },
    "migraine": {
        "name": "Dr. Hannah Lee",
        "specialization": "Neurologist",
        "contact": "hannah.lee@health.org"
    },
    "depression": {
        "name": "Dr. Priya Nair",
        "specialization": "Psychiatrist",
        "contact": "priya.nair@health.org"
    }
})

# High-level category mappings requested by UI (user-facing category names)
Disease_CATALOG.update({
    "general problem": {
        "name": "Dr. James Carter",
        "specialization": "General Physician",
        "contact": "james.carter@health.org"
    },
    "heart problem": {
        "name": "Dr. Mark Patel",
        "specialization": "Cardiologist",
        "contact": "mark.patel@health.org"
    },
    "skin problem": {
        "name": "Dr. Aisha Rahman",
        "specialization": "Dermatologist",
        "contact": "aisha.rahman@health.org"
    },
    "nerve system": {
        "name": "Dr. Hannah Lee",
        "specialization": "Neurologist",
        "contact": "hannah.lee@health.org"
    },
    "respiratory disease": {
        "name": "Dr. Omar Khan",
        "specialization": "Pulmonologist",
        "contact": "omar.khan@health.org"
    },
    "hormone and metabolism": {
        "name": "Dr. Priya Singh",
        "specialization": "Endocrinologist",
        "contact": "priya.singh@health.org"
    },
    "digestive system": {
        "name": "Dr. Miguel Torres",
        "specialization": "Gastroenterologist",
        "contact": "miguel.torres@health.org"
    },
    "renal (kidney) diseases": {
        "name": "Dr. Aisha Gomez",
        "specialization": "Nephrologist",
        "contact": "aisha.gomez@health.org"
    },
    "musculoskeletal and joint disorders": {
        "name": "Dr. Elena Rossi",
        "specialization": "Rheumatologist",
        "contact": "elena.rossi@health.org"
    },
    "infectious diseases": {
        "name": "Dr. Nina Alvarez",
        "specialization": "Infectious Disease Specialist",
        "contact": "nina.alvarez@health.org"
    },
    "cancers": {
        "name": "Dr. Michael Reed",
        "specialization": "Oncologist",
        "contact": "michael.reed@health.org"
    },
    "blood disorders": {
        "name": "Dr. Samuel Green",
        "specialization": "Hematologist",
        "contact": "samuel.green@health.org"
    },
    "mental health disorders": {
        "name": "Dr. Priya Nair",
        "specialization": "Psychiatrist",
        "contact": "priya.nair@health.org"
    },
    "other": {
        "name": "Dr. Laura Kim",
        "specialization": "General Physician",
        "contact": "laura.kim@health.org"
    }
})


def verify_conditions(conditions: List[str]) -> List[str]:
    """Return only the conditions that match known diseases in the catalog.

    Matching is done by checking whether any catalog key appears in the
    lower-cased condition text. This prevents arbitrary text from being
    treated as a disease.
    """
    verified = []
    for cond in conditions:
        if not cond or not cond.strip():
            continue
        cond_lower = cond.lower()
        for key in Disease_CATALOG.keys():
            if key in cond_lower:
                verified.append(key)
                break
    return verified


def get_assigned_doctors(verified_conditions: List[str]) -> List[Dict]:
    """Return a list of doctor detail dicts for each verified condition."""
    doctors = []
    added = set()
    for cond in verified_conditions:
        info = Disease_CATALOG.get(cond)
        if info and cond not in added:
            doctors.append({
                "condition": cond,
                "doctor_name": info["name"],
                "specialization": info["specialization"],
                "contact": info.get("contact", "")
            })
            added.add(cond)
    return doctors


def get_disease_catalog() -> List[Dict]:
    """Return a list of available disease entries for UI catalogs.

    Each entry is a dict: {"key": <catalog_key>, "name": <display_name>, "specialization": ...}
    """
    entries = []
    for key, info in Disease_CATALOG.items():
        entries.append({
            "key": key,
            "name": key.title(),
            "doctor_name": info.get("name", ""),
            "specialization": info.get("specialization", ""),
            "contact": info.get("contact", "")
        })
    # Sort alphabetically by name
    entries.sort(key=lambda e: e["name"])
    return entries


# Minimal medication catalog for basic verification (expandable)
MEDICATION_CATALOG = {
    "metformin": {"class": "biguanide", "common_uses": ["diabetes"]},
    "lisinopril": {"class": "ace inhibitor", "common_uses": ["hypertension"]},
    "amlodipine": {"class": "calcium channel blocker", "common_uses": ["hypertension"]},
    "atorvastatin": {"class": "statin", "common_uses": ["hyperlipidemia"]}
}


def verify_medications(medications: List[str]) -> List[Dict]:
    """Return medication entries with a flag indicating whether they are known.

    Each returned dict contains: name, known (bool), info (catalog entry or None)
    """
    results = []
    for med in medications:
        if not med or not med.strip():
            continue
        key = med.lower().strip()
        info = MEDICATION_CATALOG.get(key)
        results.append({
            "name": med,
            "known": bool(info),
            "info": info
        })
    return results


# Minimal allergy catalog for basic flagging (expandable)
ALLERGY_CATALOG = {"penicillin": {}, "ibuprofen": {}, "aspirin": {}}


def verify_allergies(allergies: List[str]) -> List[Dict]:
    """Flag known allergens from a small catalog."""
    results = []
    for a in allergies:
        if not a or not a.strip():
            continue
        key = a.lower().strip()
        known = key in ALLERGY_CATALOG
        results.append({"name": a, "known": known})
    return results
