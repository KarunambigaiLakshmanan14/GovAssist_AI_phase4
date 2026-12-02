import json
import os
import re
import sqlite3
import threading
import uuid
from collections import OrderedDict

import requests
from dotenv import load_dotenv
from flask import session as flask_session

from scheme_metadata import VERIFIED_SCHEME_METADATA

_BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
_APP_DIR = os.path.dirname(_BACKEND_DIR)
_ROOT_DIR = os.path.dirname(_APP_DIR)
load_dotenv(os.path.join(_APP_DIR, ".env"), override=False)
load_dotenv(os.path.join(_ROOT_DIR, ".env"), override=False)

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
DEFAULT_GEMINI_TIMEOUT = 15
MAX_HISTORY_TURNS = 20
MAX_SESSIONS = 500

_PLACEHOLDER_KEYS = {
    "",
    "your_gemini_api_key_here",
    "your-api-key",
    "replace_me",
    "changeme",
    "none",
    "null",
}

_CHAT_LOCK = threading.Lock()
_CHAT_HISTORIES: OrderedDict[str, list[dict]] = OrderedDict()

# Generic scheme title words that must NEVER match a scheme on their own
_GENERIC_TOKENS = {
    "scheme", "schemes", "yojana", "thittam", "programme", "program", "mission",
    "assistance", "support", "welfare", "benefit", "benefits", "allowance",
    "scholarship", "pension", "insurance", "subsidy", "grant", "loan", "card",
    "service", "portal", "board", "fund", "trust", "centre", "center",
    "national", "state", "central", "government", "govt", "tamil", "nadu",
    "tn", "india", "pradhan", "mantri", "pm", "chief", "minister", "ministers",
    "dr", "cm", "for", "and", "the", "with", "of", "in", "to", "a", "an",
    "on", "under", "free", "new", "special", "integrated", "comprehensive",
    "development", "empowerment", "social", "security", "management",
}

_QUERY_STOPWORDS = {
    "what", "which", "who", "whom", "whose", "where", "when", "why", "how",
    "is", "are", "was", "were", "am", "be", "been", "being", "do", "does",
    "did", "can", "could", "will", "would", "should", "shall", "may", "might",
    "tell", "me", "about", "explain", "describe", "give", "show", "list",
    "find", "details", "detail", "info", "information", "know", "want", "need",
    "please", "kindly", "available", "there", "any", "all", "some", "this",
    "that", "these", "those", "it", "its", "they", "them", "their", "my",
    "our", "your", "eligib", "eligibility", "eligible", "qualify", "criteria",
    "document", "documents", "required", "require", "needed", "apply",
    "application", "process", "procedure", "steps", "link", "url", "website",
    "portal", "official", "objective", "objectives", "description", "overview",
    "age", "income", "limit", "limits", "benefits", "benefit", "compare",
    "comparison", "between", "versus", "vs", "difference", "and", "or",
    "the", "a", "an", "for", "of", "in", "to", "on", "with", "from", "by",
    "at", "as",
}

# Explicit abbreviation / alias overrides mapped to canonical lowercase scheme names
_SCHEME_ALIASES = {
    "pm kisan": "pm-kisan samman nidhi",
    "pmkisan": "pm-kisan samman nidhi",
    "pm kisan samman nidhi": "pm-kisan samman nidhi",
    "pm kmy": "pm kisan maan dhan yojana (pm-kmy)",
    "pmkmy": "pm kisan maan dhan yojana (pm-kmy)",
    "kisan maan dhan": "pm kisan maan dhan yojana (pm-kmy)",
    "naan mudhalvan": "naan mudhalvan skill scheme",
    "nan mudhalvan": "naan mudhalvan skill scheme",
    "pudhumai penn": "pudhumai penn scheme",
    "tamizh pudhalvan": "tamizh pudhalvan scheme",
    "tamil pudhalvan": "tamizh pudhalvan scheme",
    "magalir urimai": "kalaignar magalir urimai thogai",
    "kmut": "kalaignar magalir urimai thogai",
    "ayushman bharat": "ayushman bharat pm-jay",
    "pmjay": "ayushman bharat pm-jay",
    "pm jay": "ayushman bharat pm-jay",
    "cmchis": "chief minister's comprehensive health insurance scheme",
    "pmmvy": "pradhan mantri matru vandana yojana",
    "matru vandana": "pradhan mantri matru vandana yojana",
    "muthulakshmi reddy": "dr. muthulakshmi reddy maternity benefit scheme",
    "pmay": "pradhan mantri awas yojana (pmay)",
    "pmay g": "pradhan mantri awas yojana - gramin (pmay-g)",
    "pmay gramin": "pradhan mantri awas yojana - gramin (pmay-g)",
    "pmay u": "pradhan mantri awas yojana - urban (pmay-u)",
    "pmay urban": "pradhan mantri awas yojana - urban (pmay-u)",
    "nsp": "national scholarship portal (nsp)",
    "pmmy": "pradhan mantri mudra yojana (pmmy)",
    "mudra": "pradhan mantri mudra yojana (pmmy)",
    "pmfby": "pradhan mantri fasal bima yojana (pmfby)",
    "fasal bima": "pradhan mantri fasal bima yojana (pmfby)",
    "pmjdy": "pm jan dhan yojana (pmjdy)",
    "jan dhan": "pm jan dhan yojana (pmjdy)",
    "pmjjby": "pradhan mantri jeevan jyoti bima yojana (pmjjby)",
    "pmsby": "pradhan mantri suraksha bima yojana (pmsby)",
    "pm sym": "pm shram yogi maan-dhan (pm-sym)",
    "pmsym": "pm shram yogi maan-dhan (pm-sym)",
    "pmegp": "prime minister's employment generation programme (pmegp)",
    "pmkvy": "pradhan mantri kaushal vikas yojana (pmkvy)",
    "pmuy": "pradhan mantri ujjwala yojana (pmuy)",
    "ujjwala": "pradhan mantri ujjwala yojana (pmuy)",
    "pmksy": "pm krishi sinchayee yojana (pmksy - per drop more crop)",
    "pmbjk": "pradhan mantri jan aushadhi kendra (pmbjk)",
    "jan aushadhi": "pradhan mantri jan aushadhi kendra (pmbjk)",
    "ssy": "sukanya samriddhi yojana (ssy)",
    "sukanya samriddhi": "sukanya samriddhi yojana (ssy)",
    "apy": "atal pension yojana (apy)",
    "atal pension": "atal pension yojana (apy)",
    "svanidhi": "pm svanidhi (street vendor micro credit)",
    "pm svanidhi": "pm svanidhi (street vendor micro credit)",
    "vishwakarma": "pm vishwakarma scheme",
    "pm vishwakarma": "pm vishwakarma scheme",
    "surya ghar": "pm surya ghar: muft bijli yojana",
    "pm surya ghar": "pm surya ghar: muft bijli yojana",
    "muft bijli": "pm surya ghar: muft bijli yojana",
    "pm kusum": "pm kusum scheme (solar pumps for farmers)",
    "kusum": "pm kusum scheme (solar pumps for farmers)",
    "vidyalaxmi": "pm-vidyalaxmi education loan support",
    "pm vidyalaxmi": "pm-vidyalaxmi education loan support",
    "ignoaps": "indira gandhi national old age pension scheme (ignoaps)",
    "oap": "tamil nadu old age pension scheme (oap)",
    "old age pension": "tamil nadu old age pension scheme (oap)",
    "needs": "new entrepreneur-cum-enterprise development scheme (needs)",
    "uyegp": "unemployed youth employment generation programme (uyegp)",
    "anbu karangal": "anbu karangal scheme",
    "vetri payanam": "vetri payanam (free bus travel for women)",
    "kanavu illam": "kalaignar kanavu illam scheme (tamil nadu)",
    "kcc": "kisan credit card (kcc) scheme",
    "kisan credit card": "kisan credit card (kcc) scheme",
    "e nam": "national agriculture market (e-nam)",
    "enam": "national agriculture market (e-nam)",
    "soil health card": "soil health card scheme",
    "uzhavar pathukappu": "tn uzhavar pathukappu thittam (farmers social security)",
    "aay": "antyodaya anna yojana (aay)",
    "antyodaya": "antyodaya anna yojana (aay)",
    "nfbs": "national social assistance programme - national family benefit scheme (nfbs)",
    "udid": "udid card (unique disability id - swavlamban)",
    "adip": "adip scheme (assistance to disabled persons for aids & appliances)",
    "esanjeevani": "esanjeevani national telemedicine service",
    "e sanjeevani": "esanjeevani national telemedicine service",
    "ncs": "national career service (ncs) employment support",
    "breakfast scheme": "tn chief minister's breakfast scheme (school children)",
    "day nulm": "deendayal antyodaya yojana - national urban livelihoods mission (day-nulm)",
    "day nrlm": "deendayal antyodaya yojana - national rural livelihoods mission (day-nrlm)",
    "ddu gky": "deen dayal upadhyaya grameen kaushalya yojana (ddu-gky)",
    "pm poshan": "pm poshan (mid-day meal scheme)",
    "mid day meal": "pm poshan (mid-day meal scheme)",
    "pm cares": "pm cares for children scheme",
    "jsy": "janani suraksha yojana (jsy)",
    "janani suraksha": "janani suraksha yojana (jsy)",
    "sakhi": "one stop centre (sakhi) support for women",
    "mssc": "mahila samman savings certificate (mssc)",
    "cgtmse": "credit guarantee fund trust for micro and small enterprises (cgtmse)",
    "nhdp": "national handloom development programme (nhdp)",
    "poompuhar": "poompuhar / tn handicrafts marketing & design support",
    "tnuhdb": "tn urban habitat development board (tnuhdb) housing",
    "ihhl": "swachh bharat mission - individual household latrine (ihhl)",
    "icds": "integrated child development services (icds / anganwadi)",
    "anganwadi": "integrated child development services (icds / anganwadi)",
    "moovalur": "moovalur ramamirtham ammaiyar ninaivu marriage assistance scheme",
    "nanilam": "nanilam magalir nila udami thittam (tahdco)",
    "niramaya": "national trust niramaya health insurance scheme",
    "stand up india": "stand-up india scheme",
    "tncwwb": "tncwwb children education assistance",
}

_CATEGORY_DEFINITIONS = {
    "farmer": {
        "label": "Farmers & Agriculture",
        "keywords": [
            "farmer", "farmers", "agriculture", "agricultural", "farming",
            "crop", "irrigation", "soil", "land", "kisan", "patta",
            "விவசாய", "விவசாயி", "வேளாண்", "பயிர்",
        ],
        "occupations": {"Farmer", "Agriculture"},
        "cat_terms": ("farmer", "agriculture", "crop"),
        "name_terms": ("kisan", "farmer", "fasal", "soil", "agriculture", "uzhavar", "krishi"),
    },
    "student": {
        "label": "Students & Education",
        "keywords": [
            "student", "students", "education", "educational", "scholarship",
            "scholarships", "college", "school", "study", "studying",
            "skill", "youth", "tuition", "மாணவ", "மாணவி", "கல்வி", "உதவித்தொகை",
        ],
        "occupations": {"Student"},
        "cat_terms": ("education", "scholarship", "higher education", "youth & skill", "youth skill"),
        "name_terms": ("student", "scholarship", "pudhumai penn", "tamizh pudhalvan", "naan mudhalvan", "vidyalaxmi", "breakfast", "poshan", "kaushal"),
    },
    "women": {
        "label": "Women & Maternity Welfare",
        "keywords": [
            "women", "woman", "female", "girl", "girls", "mother", "mothers",
            "maternity", "pregnant", "pregnancy", "widow", "ladies",
            "பெண்", "பெண்கள்", "மகளிர்", "தாய்", "மகப்பேறு",
        ],
        "occupations": set(),
        "genders": {"Female"},
        "cat_terms": ("women", "maternity", "widow"),
        "name_terms": ("women", "magalir", "mahila", "matru", "muthulakshmi", "pudhumai penn", "sukanya", "janani", "ujjwala", "sakhi", "nanilam"),
    },
    "senior": {
        "label": "Senior Citizens & Pensions",
        "keywords": [
            "senior", "seniors", "elderly", "old age", "aged", "pension",
            "pensioner", "retire", "retirement", "முதியோர்", "ஓய்வூதியம்",
        ],
        "occupations": set(),
        "min_age_threshold": 60,
        "cat_terms": ("senior citizen", "pension"),
        "name_terms": ("old age", "senior citizen", "pension", "ignoaps", "atal pension"),
    },
    "health": {
        "label": "Healthcare & Medical Insurance",
        "keywords": [
            "health", "healthcare", "medical", "hospital", "medicine",
            "medicines", "doctor", "telemedicine", "treatment",
            "மருத்துவ", "சுகாதார", "காப்பீடு",
        ],
        "occupations": set(),
        "cat_terms": ("healthcare", "health", "insurance"),
        "name_terms": ("health", "ayushman", "cmchis", "aushadhi", "esanjeevani", "maternity", "bima"),
    },
    "housing": {
        "label": "Housing & Energy",
        "keywords": [
            "housing", "house", "houses", "home", "homes", "flat", "flats",
            "solar", "rooftop", "electricity", "patta", "toilet",
            "வீடு", "வீட்டு", "குடியிருப்பு",
        ],
        "occupations": set(),
        "cat_terms": ("housing", "energy"),
        "name_terms": ("awas", "pmay", "kanavu illam", "habitat", "housing", "surya ghar", "bijli", "ujjwala", "latrine"),
    },
    "business": {
        "label": "Business, MSME & Employment",
        "keywords": [
            "business", "msme", "enterprise", "entrepreneur", "entrepreneurship",
            "startup", "vendor", "artisan", "handicraft", "handloom", "weaver",
            "unemployed", "employment", "job", "jobs", "self employment",
            "தொழில்", "வணிகம்", "வேலை", "வேலையில்லா",
        ],
        "occupations": {"Business Owner", "Unemployed", "Daily Wage Worker"},
        "cat_terms": ("business", "msme", "entrepreneur", "employment", "artisan", "handicraft", "livelihood"),
        "name_terms": ("mudra", "svanidhi", "vishwakarma", "pmegp", "stand-up", "uyegp", "needs", "cgtmse", "career"),
    },
    "disability": {
        "label": "Differently Abled Welfare",
        "keywords": [
            "differently abled", "disabled", "disability", "disabilities",
            "handicapped", "udid", "wheelchair", "hearing aid",
            "மாற்றுத்திறனாளி",
        ],
        "occupations": set(),
        "cat_terms": ("differently abled", "disability"),
        "name_terms": ("differently abled", "udid", "adip", "disabled", "niramaya"),
    },
    "child": {
        "label": "Child Welfare",
        "keywords": [
            "child", "children", "kids", "anganwadi", "infant",
            "குழந்தை", "குழந்தைகள்",
        ],
        "occupations": set(),
        "max_age_threshold": 18,
        "cat_terms": ("child welfare", "child"),
        "name_terms": ("child", "children", "anganwadi", "sukanya", "anbu karangal", "breakfast", "poshan"),
    },
}


def _default_db_path() -> str:
    try:
        from db import DB_PATH as CONFIGURED_DB_PATH
        if CONFIGURED_DB_PATH and os.path.exists(CONFIGURED_DB_PATH):
            return os.path.abspath(CONFIGURED_DB_PATH)
    except Exception:
        pass

    candidates = [
        os.path.join(_APP_DIR, "database", "govassist.db"),
        os.path.join(_BACKEND_DIR, "govassist.db"),
        os.path.join(_APP_DIR, "govassist.db"),
        os.path.join(_ROOT_DIR, "govassist.db"),
        "govassist.db",
    ]
    for path in candidates:
        if path and os.path.exists(path):
            return os.path.abspath(path)
    return os.path.abspath(candidates[0])


def _normalize_text(text: str) -> str:
    return re.sub(r"[^a-z0-9\s]", " ", (text or "").lower()).strip()


def _collapse_spaces(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


def _normalize_lang(lang: str | None, fallback_text: str = "") -> str:
    if lang:
        val = str(lang).strip().lower()
        if val in ("ta", "tam", "tamil"):
            return "ta"
        if val in ("tanglish", "ta-latn", "ta_en", "thanglish"):
            return "tanglish"
        if val in ("en", "eng", "english"):
            return "en"
    return detect_language(fallback_text)


def detect_language(text: str) -> str:
    """Detect Tamil ('ta'), Tanglish ('tanglish'), or English ('en')."""
    if re.search(r"[\u0B80-\u0BFF]", text or ""):
        return "ta"

    lowered = (text or "").lower()
    tanglish_markers = {
        "enna", "epdi", "eppadi", "sollunga", "sollu", "venum", "vendum",
        "irukka", "iruka", "kidaikkum", "kidaikuma", "pannanum", "panradhu",
        "yaarukku", "yarukku", "indha", "andha", "panni", "kudunga",
        "theriyuma", "solla", "palan", "thakuthi", "taguthi",
        "aavanam", "aavangal", "vanakkam", "nandri", "irukkinga",
    }
    english_markers = {
        "what", "who", "how", "is", "are", "the", "for", "can", "i",
        "explain", "tell", "about", "available", "benefits", "eligible",
        "documents", "required", "apply", "which", "schemes", "scheme",
        "hello", "hi", "good", "morning", "evening",
    }
    words = re.findall(r"[a-z]+", lowered)
    ta_hits = sum(1 for w in words if w in tanglish_markers)
    en_hits = sum(1 for w in words if w in english_markers)

    if ta_hits >= 2 and ta_hits >= en_hits:
        return "tanglish"
    if ta_hits == 1 and en_hits == 0:
        return "tanglish"
    return "en"


def _parse_json_field(raw_val, default):
    if raw_val is None:
        return default
    if isinstance(raw_val, (dict, list)):
        return raw_val
    text = str(raw_val).strip()
    if not text:
        return default
    try:
        parsed = json.loads(text)
        if isinstance(parsed, type(default)):
            return parsed
    except (ValueError, TypeError):
        pass
    if isinstance(default, list):
        return [item.strip() for item in text.split(",") if item.strip()]
    return default


def _format_rules_fields(rules: dict, row: dict) -> tuple[str, str, str]:
    """Derive human-readable eligibility, age limit, and income limit strictly from DB rules/columns."""
    min_age = rules.get("min_age", row.get("min_age"))
    max_age = rules.get("max_age", row.get("max_age"))
    max_income = rules.get("max_income", row.get("income_limit") or row.get("max_income"))

    if min_age is not None and max_age is not None:
        age_limit = f"{min_age} to {max_age} years"
    elif min_age is not None:
        age_limit = f"Minimum {min_age} years"
    elif max_age is not None:
        age_limit = f"Maximum {max_age} years"
    elif row.get("age_limit"):
        age_limit = str(row.get("age_limit")).strip()
    else:
        age_limit = ""

    if max_income is not None and str(max_income).strip() != "":
        try:
            income_limit = f"Up to ₹{int(float(max_income)):,} per year"
        except (ValueError, TypeError):
            income_limit = str(max_income).strip()
    else:
        income_limit = ""

    explicit_elig = str(row.get("eligibility") or row.get("eligibility_criteria") or "").strip()
    if explicit_elig:
        return explicit_elig, age_limit, income_limit

    criteria_parts: list[str] = []
    level = str(row.get("level") or "").strip()
    state = str(row.get("state") or "").strip()
    if level == "State" and state:
        criteria_parts.append(f"Resident of {state}")
    elif level == "Central" and state:
        criteria_parts.append(f"Coverage: {state}")

    occupations = rules.get("occupation")
    if isinstance(occupations, list) and occupations:
        criteria_parts.append(f"Occupation: {', '.join(str(o) for o in occupations)}")

    genders = rules.get("gender")
    if isinstance(genders, list) and genders:
        criteria_parts.append(f"Gender: {', '.join(str(g) for g in genders)}")

    if age_limit:
        criteria_parts.append(f"Age Limit: {age_limit}")

    if income_limit:
        criteria_parts.append(f"Annual Income Limit: {income_limit}")

    if rules.get("land_required"):
        criteria_parts.append("Agricultural land ownership required")

    for k, v in rules.items():
        if k not in ("min_age", "max_age", "max_income", "gender", "occupation", "land_required"):
            criteria_parts.append(f"{k.replace('_', ' ').title()}: {v}")

    eligibility = "; ".join(criteria_parts)
    return eligibility, age_limit, income_limit


def load_schemes(db_path: str | None = None) -> list[dict]:
    """Load and normalize scheme records from SQLite along with verified official metadata."""
    path = db_path or _default_db_path()
    schemes: list[dict] = []
    if not path or not os.path.exists(path):
        return schemes

    conn = sqlite3.connect(path)
    try:
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r[0] for r in cur.fetchall()]
        scheme_tables = [t for t in tables if "scheme" in t.lower()]

        for tbl in scheme_tables:
            cur.execute(f"PRAGMA table_info({tbl})")
            cols = [c[1] for c in cur.fetchall()]
            if not cols:
                continue
            order_col = "id" if "id" in cols else cols[0]
            cur.execute(f"SELECT * FROM {tbl} ORDER BY {order_col} ASC")
            for r in cur.fetchall():
                row = {cols[i]: r[i] for i in range(min(len(cols), len(r)))}
                name = (
                    row.get("name_en")
                    or row.get("name")
                    or row.get("scheme_name")
                    or row.get("title")
                    or ""
                )
                clean_name = str(name or "").strip()
                if not clean_name:
                    continue

                raw_id = row.get("id")
                try:
                    int_id = int(raw_id) if raw_id is not None else len(schemes) + 1
                except (ValueError, TypeError):
                    int_id = len(schemes) + 1

                meta = VERIFIED_SCHEME_METADATA.get(int_id, {})

                rules = _parse_json_field(row.get("rules"), {})
                docs_list = _parse_json_field(row.get("documents") or row.get("required_documents"), [])
                docs_list = [str(d).strip() for d in docs_list if str(d).strip()]

                eligibility, age_limit, income_limit = _format_rules_fields(rules, row)
                level = str(row.get("level") or row.get("govt_level") or "").strip()
                state = str(row.get("state") or ("Tamil Nadu" if level == "State" else "All India" if level == "Central" else "")).strip()
                category = str(row.get("category") or row.get("sector") or "General").strip()
                benefit = str(row.get("benefit") or row.get("benefits") or "").strip()
                portal_url = str(row.get("official_url") or row.get("portal_url") or row.get("website") or "").strip()
                description = str(row.get("description") or row.get("overview") or meta.get("description") or "").strip()
                objectives = str(row.get("objectives") or row.get("objective") or meta.get("objectives") or "").strip()
                app_process = str(row.get("application_process") or row.get("how_to_apply") or meta.get("application_process") or "").strip()

                schemes.append({
                    "id": int_id,
                    "name": clean_name,
                    "name_en": clean_name,
                    "category": category,
                    "level": level or "State",
                    "state": state,
                    "benefit": benefit,
                    "description": description,
                    "objectives": objectives,
                    "eligibility": eligibility,
                    "age_limit": age_limit,
                    "income_limit": income_limit,
                    "rules": rules,
                    "documents_list": docs_list,
                    "documents": ", ".join(docs_list),
                    "application_process": app_process,
                    "portal_url": portal_url,
                    "official_url": portal_url,
                })
    finally:
        conn.close()

    unique: list[dict] = []
    seen = set()
    for s in schemes:
        key = s["name"].lower()
        if key not in seen:
            seen.add(key)
            unique.append(s)
    return unique


def _extract_acronyms(name: str) -> list[str]:
    return [m.strip().lower() for m in re.findall(r"\(([^)]+)\)", name or "") if m.strip()]


def _distinguishing_tokens(text: str) -> list[str]:
    norm = _normalize_text(text)
    return [
        t for t in norm.split()
        if len(t) >= 2 and t not in _GENERIC_TOKENS and t not in _QUERY_STOPWORDS
    ]


def _score_scheme_match(query: str, scheme: dict) -> float:
    q_low = (query or "").lower().strip()
    q_norm = _collapse_spaces(_normalize_text(q_low))
    if not q_norm:
        return 0.0

    name_low = scheme["name"].lower()
    name_norm = _collapse_spaces(_normalize_text(name_low))
    name_no_parens = _collapse_spaces(_normalize_text(re.sub(r"\([^)]*\)", " ", name_low)))

    if name_norm in q_norm or (name_no_parens and len(name_no_parens) >= 6 and name_no_parens in q_norm):
        return 120.0

    best_alias_score = 0.0
    for alias, target_name in _SCHEME_ALIASES.items():
        if re.search(r"\b" + re.escape(alias) + r"\b", q_norm):
            if target_name == name_low:
                best_alias_score = max(best_alias_score, 110.0 + len(alias))
    if best_alias_score > 0:
        return best_alias_score

    for acr in _extract_acronyms(name_low):
        acr_norm = _collapse_spaces(_normalize_text(acr))
        if len(acr_norm) >= 3 and re.search(r"\b" + re.escape(acr_norm) + r"\b", q_norm):
            return 100.0 + len(acr_norm)

    core_tokens = [t for t in name_no_parens.split() if t not in _GENERIC_TOKENS]
    core_phrase = " ".join(core_tokens)
    if core_phrase and len(core_phrase) >= 5 and re.search(r"\b" + re.escape(core_phrase) + r"\b", q_norm):
        return 95.0 + len(core_phrase)

    q_dist = set(_distinguishing_tokens(q_norm))
    s_dist = [t for t in _normalize_text(name_low).split() if len(t) >= 2 and t not in _GENERIC_TOKENS]
    if not q_dist or not s_dist:
        return 0.0

    matched_s = [t for t in s_dist if t in q_dist]
    if not matched_s:
        return 0.0

    ratio = len(matched_s) / len(s_dist)
    if len(s_dist) == 1 and len(matched_s) == 1 and len(matched_s[0]) >= 4:
        return 80.0
    if len(matched_s) == len(s_dist):
        return 90.0 + len(matched_s)
    if len(matched_s) >= 2 and ratio >= 0.5:
        return 60.0 + (ratio * 20.0) + len(matched_s)

    return 0.0


def match_schemes(query: str, schemes: list[dict]) -> list[dict]:
    """Match ONLY the specific scheme(s) referenced in the user query."""
    scored: list[tuple[float, dict]] = []
    for s in schemes:
        sc = _score_scheme_match(query, s)
        if sc >= 60.0:
            scored.append((sc, s))

    if not scored:
        return []

    scored.sort(key=lambda item: (-item[0], item[1]["id"]))
    if _is_comparison(query):
        return [item[1] for item in scored[:3]]
    return [scored[0][1]]


def _is_comparison(query: str) -> bool:
    q = (query or "").lower()
    return any(re.search(r"\b" + re.escape(w) + r"\b", q) for w in ["compare", "comparison", "difference", "vs", "versus", "oppidu"])


def _strip_leading_greeting(text: str) -> str:
    return re.sub(
        r"^(?:hi+|hello+|hey+|good\s+(?:morning|afternoon|evening)|vanakkam|namaste|வணக்கம்)[\s,!.\-:]+",
        "",
        (text or "").strip(),
        flags=re.IGNORECASE,
    ).strip()


def _detect_greeting_reply(text: str, lang: str) -> str | None:
    """Detect greetings & small talk without querying the database."""
    raw = (text or "").strip()
    low = re.sub(r"[!?.,]+$", "", raw.lower()).strip()

    if re.fullmatch(
        r"(?:hi+|hii+|hello+|helo+|hey+|good\s+(?:morning|afternoon|evening)|vanakkam|namaste|greetings|வணக்கம்)(?:\s+(?:there|bot|ai|govassist|sir|madam))?",
        low,
    ):
        if lang == "ta":
            return "வணக்கம்! GovAssist AI-க்கு வரவேற்கிறோம். அரசு நலத்திட்டங்களைக் கண்டறிய நான் உங்களுக்கு எவ்வாறு உதவ முடியும்?"
        if lang == "tanglish":
            return "Vanakkam! GovAssist AI-ku varaverkirom. Ungalukku government welfare schemes pathi epdi help pannalam?"
        return "Hello! Welcome to GovAssist AI. How can I help you discover government welfare schemes today?"

    if re.fullmatch(
        r"(?:how\s+are\s+you(?:\s+doing)?|how\s+r\s+u|how\s+are\s+u|how\s+do\s+you\s+do|how(?:'s|\s+is)\s+it\s+going|eppadi\s+irukkinga|epdi\s+irukinga|நலமா)",
        low,
    ):
        if lang == "ta":
            return "நான் நலமாக இருக்கிறேன்! அரசுத் திட்டங்கள் குறித்து நான் உங்களுக்கு எவ்வாறு உதவ முடியும்?"
        if lang == "tanglish":
            return "Naan nalla irukken! Government schemes pathi ungalukku epdi help pannalam?"
        return "I'm doing well! How can I assist you with government schemes?"

    if re.fullmatch(r"(?:thanks|thank\s+you|thankyou|ty|nandri|நன்றி|ok|okay|cool|great|bye|goodbye)", low):
        if lang == "ta":
            return "நன்றி! மேலும் ஏதேனும் அரசுத் திட்டம் குறித்து அறிய வேண்டுமானால் கேளுங்கள்."
        if lang == "tanglish":
            return "Nandri! Vera edhavadhu government scheme pathi theriyanum-na kelunga."
        return "You're welcome! Let me know if you have any more questions about government schemes."

    if re.fullmatch(r"(?:help|who\s+are\s+you|what\s+can\s+you\s+do|உதவி)", low):
        if lang == "ta":
            return (
                "நான் GovAssist AI உதவியாளர். நீங்கள் ஒரு திட்டத்தின் பெயரைக் குறிப்பிட்டு அதன் பயன்கள், தகுதி, "
                "தேவையான ஆவணங்கள் மற்றும் விண்ணப்பிக்கும் முறையைக் கேட்கலாம் (எ.கா., 'நான் முதல்வன் திட்டம்', 'PM-KISAN')."
            )
        return (
            "I am the GovAssist AI Scheme Assistant. You can ask me about any Central or Tamil Nadu government scheme "
            "(for example, 'What is Naan Mudhalvan?' or 'Explain PM-KISAN'), search schemes for farmers, "
            "students, women, or senior citizens, or ask follow-up questions about eligibility, benefits, and required documents."
        )

    return None


def _detect_level_filter(query: str) -> str | None:
    q = (query or "").lower()
    wants_state = any(k in q for k in ("tamil nadu", "tamilnadu", "state government", "state govt", "tn schemes", "state schemes", "மாநில"))
    wants_central = any(k in q for k in ("central government", "central govt", "central schemes", "all india", "union government", "மத்திய"))
    if wants_state and not wants_central:
        return "State"
    if wants_central and not wants_state:
        return "Central"
    return None


def _detect_category_query(query: str) -> str | None:
    q = (query or "").lower().strip()
    has_discovery_cue = any(
        re.search(r"\b" + re.escape(w) + r"\b", q)
        for w in (
            "scheme", "schemes", "available", "list", "show", "what", "which",
            "recommend", "suggest", "options", "programs", "programmes", "yojana", "thittam",
        )
    ) or any(w in q for w in ("திட்டங்கள்", "திட்டம்", "என்னென்ன"))
    if not has_discovery_cue:
        return None

    if re.search(r"\b(?:tell me about|what is|explain)\s+(?:the\s+)?[a-z0-9\s\-]+(?:scheme|yojana|thittam)\b", q):
        if not re.search(r"\bschemes?\s+(?:available\s+)?for\b", q):
            return None

    for cat_key, cfg in _CATEGORY_DEFINITIONS.items():
        for kw in cfg["keywords"]:
            if kw.isascii():
                if re.search(r"\b" + re.escape(kw) + r"\b", q):
                    return cat_key
            elif kw in q:
                return cat_key
    return None


def _filter_schemes_by_category(cat_key: str, schemes: list[dict], level_filter: str | None = None) -> list[dict]:
    cfg = _CATEGORY_DEFINITIONS.get(cat_key)
    if not cfg:
        return []

    matches: list[dict] = []
    for s in schemes:
        if level_filter and s["level"].lower() != level_filter.lower():
            continue

        rules = s.get("rules") or {}
        cat_low = s["category"].lower()
        name_low = s["name"].lower()
        occs = set(rules.get("occupation") or [])
        genders = set(rules.get("gender") or [])

        hit = False
        if cfg.get("occupations") and (occs & cfg["occupations"]):
            hit = True
        if cfg.get("genders") and (genders & cfg["genders"]):
            hit = True
        if "min_age_threshold" in cfg and rules.get("min_age", 0) >= cfg["min_age_threshold"]:
            hit = True
        if "max_age_threshold" in cfg and rules.get("max_age") is not None and rules.get("max_age") <= cfg["max_age_threshold"]:
            hit = True
        if any(t in cat_low for t in cfg.get("cat_terms", ())):
            hit = True
        if any(t in name_low for t in cfg.get("name_terms", ())):
            hit = True

        if cat_key == "farmer" and rules.get("land_required"):
            hit = True

        if hit:
            matches.append(s)

    return matches


def _looks_like_explicit_unknown_scheme(query: str) -> bool:
    q = (query or "").lower().strip()
    anaphora = {
        "this", "that", "it", "this scheme", "that scheme", "the scheme",
        "same scheme", "above scheme", "previous scheme", "one",
    }

    m = re.search(
        r"(?:tell me about|what is|explain|details (?:of|about)|about|info on)\s+(?:the\s+)?(.+?)(?:\?|$)",
        q,
    )
    if m:
        subject = re.sub(r"[?!.,]+$", "", m.group(1)).strip()
        if subject and subject not in anaphora and not any(
            k in subject for k in ("benefit", "eligibility", "document", "apply", "age", "income", "objective", "process", "procedure", "link")
        ):
            return True

    if re.search(r"\b[a-z]{2,}\s+(?:scheme|yojana|thittam)\b", q):
        if not re.search(r"\b(?:this|that|the|same|above|previous)\s+(?:scheme|yojana|thittam)\b", q):
            return True

    return False


def _is_followup(query: str) -> bool:
    q = (query or "").lower().strip()
    if _looks_like_explicit_unknown_scheme(q):
        return False

    followup_cues = (
        "benefit", "benefits", "palan", "amount", "stipend", "assistance",
        "eligib", "qualify", "who can apply", "who is eligible", "thakuthi", "taguthi",
        "age limit", "income limit", "age", "income", "criteria",
        "document", "documents", "required", "proof", "certificate", "aavanam", "aavangal",
        "apply", "how to", "how can i", "application", "steps", "procedure", "process",
        "link", "url", "website", "portal", "official",
        "objective", "objectives", "description", "details", "more about",
        "this scheme", "that scheme", "the scheme", "about it", "for it", "of it",
    )
    if any(cue in q for cue in followup_cues):
        return True
    return len(q.split()) <= 6


def _detect_focus(query: str) -> str:
    q = (query or "").lower()
    if any(k in q for k in ["benefit", "palan", "amount", "stipend", "kidaikkum", "what do i get"]):
        return "benefit"
    if any(k in q for k in ["eligib", "qualify", "thakuthi", "taguthi", "age", "income", "yaarukku", "yarukku", "who can apply"]):
        return "eligibility"
    if any(k in q for k in ["document", "aavanam", "aavangal", "proof", "certificate"]):
        return "documents"
    if any(k in q for k in ["apply", "vinappam", "portal", "website", "url", "link", "process", "procedure", "steps"]):
        return "apply"
    if any(k in q for k in ["objective", "objectives", "purpose", "aim", "goal"]):
        return "objectives"
    return "all"


def _build_scheme_facts_dict(s: dict) -> dict:
    """Build a verified, sparse dictionary containing ONLY non-empty, verified scheme fields."""
    rules = s.get("rules") or {}

    occupations = rules.get("occupation")
    genders = rules.get("gender")
    eligibility_details = []
    if s["level"] == "State" and s["state"]:
        eligibility_details.append(f"State / Residency: {s['state']} residents")
    elif s["level"] == "Central" and s["state"]:
        eligibility_details.append(f"Coverage: {s['state']}")
    if isinstance(occupations, list) and occupations:
        eligibility_details.append(f"Occupation: {', '.join(str(o) for o in occupations)}")
    if isinstance(genders, list) and genders:
        eligibility_details.append(f"Gender: {', '.join(str(g) for g in genders)}")
    if s["age_limit"]:
        eligibility_details.append(f"Age Limit: {s['age_limit']}")
    if s["income_limit"]:
        eligibility_details.append(f"Income Limit: {s['income_limit']}")
    if rules.get("land_required"):
        eligibility_details.append("Land Requirement: Agricultural land ownership required")

    description = s["description"] or (
        f"{s['name']} is a {s['level']} Government scheme ({s['state'] or 'India'}) "
        f"under the {s['category']} category offering {s['benefit']}."
        if s["benefit"]
        else f"{s['name']} is a {s['level']} Government scheme ({s['state'] or 'India'}) under the {s['category']} category."
    )

    facts: dict = {
        "id": s["id"],
        "scheme_name": s["name"],
        "government_level": f"{s['level']} ({s['state']})" if s["state"] else s["level"],
        "category": s["category"],
        "description": description,
    }
    if s["objectives"]:
        facts["objectives"] = s["objectives"]
    if eligibility_details:
        facts["eligibility_criteria"] = eligibility_details
    if s["age_limit"]:
        facts["age_limit"] = s["age_limit"]
    if s["income_limit"]:
        facts["income_limit"] = s["income_limit"]
    if s["benefit"]:
        facts["benefits"] = s["benefit"]
    if s["documents_list"]:
        facts["required_documents"] = s["documents_list"]
    if s["application_process"]:
        facts["application_procedure"] = s["application_process"]
    if s["portal_url"]:
        facts["official_application_link"] = s["portal_url"]

    return facts


def _format_scheme(s: dict, lang: str, focus: str = "all") -> str:
    """Format ONLY verified available fields cleanly — never print 'Information not available'."""
    facts = _build_scheme_facts_dict(s)
    header = f"### {facts['scheme_name']}\n* **Government Level:** {facts['government_level']}\n* **Category:** {facts['category']}"

    if lang == "ta":
        lines = [header]
        if focus == "benefit":
            if "benefits" in facts:
                lines.append(f"* **பயன்கள்:** {facts['benefits']}")
            if "official_application_link" in facts:
                lines.append(f"* **அதிகாரப்பூர்வ இணையதளம்:** {facts['official_application_link']}")
            return "\n".join(lines)

        if focus == "eligibility":
            if "eligibility_criteria" in facts:
                lines.append("* **தகுதி விவரங்கள்:**\n" + "\n".join(f"  - {e}" for e in facts["eligibility_criteria"]))
            if "official_application_link" in facts:
                lines.append(f"* **அதிகாரப்பூர்வ இணையதளம்:** {facts['official_application_link']}")
            return "\n".join(lines)

        if focus == "documents":
            if "required_documents" in facts:
                lines.append("* **தேவையான ஆவணங்கள்:**\n" + "\n".join(f"  - {d}" for d in facts["required_documents"]))
            if "official_application_link" in facts:
                lines.append(f"* **அதிகாரப்பூர்வ இணையதளம்:** {facts['official_application_link']}")
            return "\n".join(lines)

        if focus == "apply":
            if "application_procedure" in facts:
                lines.append(f"* **விண்ணப்பிக்கும் முறை:** {facts['application_procedure']}")
            if "official_application_link" in facts:
                lines.append(f"* **அதிகாரப்பூர்வ இணையதளம்:** {facts['official_application_link']}")
            return "\n".join(lines)

        if focus == "objectives":
            if "objectives" in facts:
                lines.append(f"* **நோக்கங்கள்:** {facts['objectives']}")
            else:
                lines.append(f"* **விளக்கம்:** {facts['description']}")
            return "\n".join(lines)

        lines.append(f"* **விளக்கம்:** {facts['description']}")
        if "objectives" in facts:
            lines.append(f"* **நோக்கங்கள்:** {facts['objectives']}")
        if "eligibility_criteria" in facts:
            lines.append("* **தகுதி விவரங்கள்:**\n" + "\n".join(f"  - {e}" for e in facts["eligibility_criteria"]))
        if "benefits" in facts:
            lines.append(f"* **பயன்கள்:** {facts['benefits']}")
        if "required_documents" in facts:
            lines.append("* **தேவையான ஆவணங்கள்:**\n" + "\n".join(f"  - {d}" for d in facts["required_documents"]))
        if "application_procedure" in facts:
            lines.append(f"* **விண்ணப்பிக்கும் முறை:** {facts['application_procedure']}")
        if "official_application_link" in facts:
            lines.append(f"* **அதிகாரப்பூர்வ இணையதளம்:** {facts['official_application_link']}")
        return "\n".join(lines)

    # English / Tanglish clean structured formatting (omits any missing fields gracefully)
    lines = [header]
    if focus == "benefit":
        if "benefits" in facts:
            lines.append(f"* **Benefits:** {facts['benefits']}")
        if "official_application_link" in facts:
            lines.append(f"* **Official Application Link:** {facts['official_application_link']}")
        return "\n".join(lines)

    if focus == "eligibility":
        if "eligibility_criteria" in facts:
            lines.append("* **Eligibility Criteria:**\n" + "\n".join(f"  - {e}" for e in facts["eligibility_criteria"]))
        if "official_application_link" in facts:
            lines.append(f"* **Official Application Link:** {facts['official_application_link']}")
        return "\n".join(lines)

    if focus == "documents":
        if "required_documents" in facts:
            lines.append("* **Required Documents:**\n" + "\n".join(f"  - {d}" for d in facts["required_documents"]))
        if "official_application_link" in facts:
            lines.append(f"* **Official Application Link:** {facts['official_application_link']}")
        return "\n".join(lines)

    if focus == "apply":
        if "application_procedure" in facts:
            lines.append(f"* **Application Procedure:** {facts['application_procedure']}")
        if "required_documents" in facts:
            lines.append("* **Required Documents:**\n" + "\n".join(f"  - {d}" for d in facts["required_documents"]))
        if "official_application_link" in facts:
            lines.append(f"* **Official Application Link:** {facts['official_application_link']}")
        return "\n".join(lines)

    if focus == "objectives":
        if "objectives" in facts:
            lines.append(f"* **Objectives:** {facts['objectives']}")
        else:
            lines.append(f"* **Scheme Description:** {facts['description']}")
        if "official_application_link" in facts:
            lines.append(f"* **Official Application Link:** {facts['official_application_link']}")
        return "\n".join(lines)

    lines.append(f"* **Scheme Description:** {facts['description']}")
    if "objectives" in facts:
        lines.append(f"* **Objectives:** {facts['objectives']}")
    if "eligibility_criteria" in facts:
        lines.append("* **Eligibility Criteria:**\n" + "\n".join(f"  - {e}" for e in facts["eligibility_criteria"]))
    if "benefits" in facts:
        lines.append(f"* **Benefits:** {facts['benefits']}")
    if "required_documents" in facts:
        lines.append("* **Required Documents:**\n" + "\n".join(f"  - {d}" for d in facts["required_documents"]))
    if "application_procedure" in facts:
        lines.append(f"* **Application Procedure:** {facts['application_procedure']}")
    if "official_application_link" in facts:
        lines.append(f"* **Official Application Link:** {facts['official_application_link']}")
    return "\n".join(lines)


def _format_category_list(cat_key: str, matched: list[dict], level_filter: str | None, lang: str) -> str:
    cfg = _CATEGORY_DEFINITIONS[cat_key]
    label = cfg["label"]
    if not matched:
        return f"No matching schemes were found for {label}."

    state_schemes = [s for s in matched if s["level"].lower() == "state"]
    central_schemes = [s for s in matched if s["level"].lower() == "central"]

    lines = [f"### {label} ({len(matched)} Verified Schemes)"]
    if state_schemes and level_filter != "Central":
        lines.append("\n**Tamil Nadu State Government Schemes:**")
        for idx, s in enumerate(state_schemes, start=1):
            entry = [f"{idx}. **{s['name']}** ({s['category']})"]
            if s["benefit"]:
                entry.append(f"   - Benefits: {s['benefit']}")
            if s["portal_url"]:
                entry.append(f"   - Official Link: {s['portal_url']}")
            lines.append("\n".join(entry))

    if central_schemes and level_filter != "State":
        lines.append("\n**Central Government Schemes:**")
        for idx, s in enumerate(central_schemes, start=1):
            entry = [f"{idx}. **{s['name']}** ({s['category']})"]
            if s["benefit"]:
                entry.append(f"   - Benefits: {s['benefit']}")
            if s["portal_url"]:
                entry.append(f"   - Official Link: {s['portal_url']}")
            lines.append("\n".join(entry))

    lines.append("\nAsk about any specific scheme name above to view its full eligibility criteria, documents, and application details.")
    return "\n".join(lines)


def _get_gemini_config() -> dict:
    api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    model = (os.getenv("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    try:
        timeout = int(os.getenv("GEMINI_TIMEOUT_SECONDS") or DEFAULT_GEMINI_TIMEOUT)
    except ValueError:
        timeout = DEFAULT_GEMINI_TIMEOUT
    configured = bool(api_key) and api_key.lower() not in _PLACEHOLDER_KEYS
    return {
        "api_key": api_key,
        "model": model,
        "timeout": max(3, min(timeout, 60)),
        "configured": configured,
    }


def _call_gemini_api(
    user_message: str,
    lang: str,
    history: list[dict],
    matched_schemes: list[dict],
    focus: str,
    is_category: bool = False,
) -> tuple[str | None, str]:
    """Generate a clean, natural response strictly grounded in verified scheme records."""
    cfg = _get_gemini_config()
    if not cfg["configured"]:
        return None, "missing_api_key"

    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{cfg['model']}:generateContent"

    system_instruction = (
        "You are GovAssist AI, a reliable, citizen-friendly Government Welfare Scheme Assistant.\n"
        "STRICT RULES:\n"
        "1. Use ONLY the verified scheme records in VERIFIED_SCHEME_CONTEXT JSON below.\n"
        "2. NEVER invent, guess, or extrapolate scheme names, eligibility limits, benefits, documents, or URLs.\n"
        "3. If a field is not present in VERIFIED_SCHEME_CONTEXT, simply SKIP that field naturally. "
        "NEVER output phrases like 'Information not available in the database', 'not found in database', or 'currently unavailable'.\n"
        "4. Answer ONLY about the scheme(s) in VERIFIED_SCHEME_CONTEXT. Do NOT mention unrelated schemes.\n"
        "5. Keep Tamil Nadu State Government schemes and Central Government schemes clearly separated.\n"
        "6. Use clean headings and bullet points so ordinary citizens can read the answer easily.\n"
        "7. Preserve every official_application_link URL verbatim without altering or shortening it.\n"
        "8. Respond in Tamil if RESPONSE_LANGUAGE is 'ta', Tanglish if 'tanglish', or clear English if 'en'."
    )

    grounded_context = {
        "RESPONSE_LANGUAGE": lang,
        "QUERY_FOCUS": focus,
        "IS_CATEGORY_LIST": is_category,
        "VERIFIED_SCHEME_CONTEXT": [_build_scheme_facts_dict(s) for s in matched_schemes],
    }

    contents = []
    for msg in history[-6:]:
        role = "model" if msg.get("role") == "assistant" else "user"
        txt = str(msg.get("content") or "").strip()
        if txt:
            contents.append({"role": role, "parts": [{"text": txt}]})

    prompt_text = (
        f"VERIFIED_SCHEME_CONTEXT:\n{json.dumps(grounded_context, ensure_ascii=False)}\n\n"
        f"USER_QUESTION:\n{user_message}"
    )
    contents.append({"role": "user", "parts": [{"text": prompt_text}]})

    payload = {
        "system_instruction": {"parts": [{"text": system_instruction}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.1,
            "topP": 0.85,
            "maxOutputTokens": 1024,
        },
    }
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": cfg["api_key"],
    }

    try:
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=cfg["timeout"])
        if resp.status_code == 429:
            return None, "rate_limited"
        if resp.status_code >= 400:
            return None, "api_error"
        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            return None, "api_error"
        parts = (candidates[0].get("content") or {}).get("parts") or []
        chunks = [p.get("text", "") for p in parts if isinstance(p, dict) and p.get("text")]
        reply_text = "\n".join(chunks).strip()
        if not reply_text:
            return None, "api_error"
        return reply_text, "ok"
    except requests.Timeout:
        return None, "timeout"
    except (requests.RequestException, ValueError, TypeError, KeyError):
        return None, "api_error"


def _get_or_init_history(target: dict) -> list[dict]:
    """Maintain chat history server-side to avoid exceeding browser cookie size limits."""
    sid = target.get("_chat_sid")
    if isinstance(sid, str) and sid:
        with _CHAT_LOCK:
            if sid in _CHAT_HISTORIES:
                _CHAT_HISTORIES.move_to_end(sid)
                return list(_CHAT_HISTORIES[sid])

    inline_history = target.get("chat_history")
    return list(inline_history) if isinstance(inline_history, list) else []


def _append_history(target: dict, user_msg: str, assistant_msg: str) -> None:
    sid = target.get("_chat_sid")
    if not isinstance(sid, str) or not sid:
        sid = uuid.uuid4().hex
        target["_chat_sid"] = sid
        if hasattr(target, "modified"):
            target.modified = True

    with _CHAT_LOCK:
        hist = _CHAT_HISTORIES.get(sid)
        if hist is None:
            hist = []
            _CHAT_HISTORIES[sid] = hist
        hist.append({"role": "user", "content": user_msg})
        hist.append({"role": "assistant", "content": assistant_msg})
        if len(hist) > MAX_HISTORY_TURNS:
            _CHAT_HISTORIES[sid] = hist[-MAX_HISTORY_TURNS:]
        _CHAT_HISTORIES.move_to_end(sid)
        while len(_CHAT_HISTORIES) > MAX_SESSIONS:
            _CHAT_HISTORIES.popitem(last=False)


def process_chat_message_detailed(
    message: str,
    session_state: dict | None = None,
    db_path: str | None = None,
    lang: str | None = None,
) -> dict:
    """Process a user message with strict verified scheme grounding and conversation memory."""
    target = session_state if session_state is not None else flask_session
    text = (message or "").strip()
    resolved_lang = _normalize_lang(lang, text)

    if not text:
        msg = (
            "தயவுசெய்து உங்களுக்குத் தேவையான திட்டத்தின் பெயர் அல்லது கேள்வியை உள்ளிடவும்."
            if resolved_lang == "ta"
            else "Ungalukku vendiya scheme name illa kelvi-ah type pannunga."
            if resolved_lang == "tanglish"
            else "Please enter a scheme name or question."
        )
        return {"reply": msg, "mode": "validation", "ai_status": "skipped", "active_scheme": target.get("last_scheme_name"), "language": resolved_lang}

    # 1. Pure greeting / conversational small talk
    greeting_reply = _detect_greeting_reply(text, resolved_lang)
    if greeting_reply:
        return {
            "reply": greeting_reply,
            "mode": "conversational",
            "ai_status": "skipped",
            "active_scheme": target.get("last_scheme_name"),
            "language": resolved_lang,
        }

    effective_query = _strip_leading_greeting(text) or text
    schemes = load_schemes(db_path)
    history = _get_or_init_history(target)
    focus = _detect_focus(effective_query)

    # 2. Direct scheme matching (strictly scheme-specific)
    matched = match_schemes(effective_query, schemes)
    if matched:
        if _is_comparison(effective_query) and len(matched) >= 2:
            target["last_scheme_name"] = matched[0]["name"]
            target["last_scheme_id"] = matched[0]["id"]
            if hasattr(target, "modified"):
                target.modified = True
            ai_reply, ai_status = _call_gemini_api(effective_query, resolved_lang, history, matched, focus="all")
            reply = ai_reply or "\n\n---\n\n".join(_format_scheme(s, resolved_lang, focus="all") for s in matched)
            return {
                "reply": reply,
                "mode": "gemini" if ai_reply else "verified_scheme",
                "ai_status": ai_status,
                "active_scheme": matched[0]["name"],
                "language": resolved_lang,
            }

        scheme_obj = matched[0]
        target["last_scheme_name"] = scheme_obj["name"]
        target["last_scheme_id"] = scheme_obj["id"]
        if hasattr(target, "modified"):
            target.modified = True

        ai_reply, ai_status = _call_gemini_api(effective_query, resolved_lang, history, [scheme_obj], focus=focus)
        reply = ai_reply or _format_scheme(scheme_obj, resolved_lang, focus=focus)
        return {
            "reply": reply,
            "mode": "gemini" if ai_reply else "verified_scheme",
            "ai_status": ai_status,
            "active_scheme": scheme_obj["name"],
            "language": resolved_lang,
        }

    # 3. Ordinal selection from previously listed category schemes
    listed_ids = target.get("last_listed_scheme_ids") or []
    if isinstance(listed_ids, list) and listed_ids:
        ordinal_map = [
            (r"\b(?:first|1st)\b", 0),
            (r"\b(?:second|2nd)\b", 1),
            (r"\b(?:third|3rd)\b", 2),
            (r"\b(?:fourth|4th)\b", 3),
            (r"\b(?:fifth|5th)\b", 4),
        ]
        q_low = effective_query.lower()
        for pat, idx in ordinal_map:
            if re.search(pat, q_low) and idx < len(listed_ids):
                chosen = next((s for s in schemes if s["id"] == listed_ids[idx]), None)
                if chosen:
                    target["last_scheme_name"] = chosen["name"]
                    target["last_scheme_id"] = chosen["id"]
                    if hasattr(target, "modified"):
                        target.modified = True
                    ai_reply, ai_status = _call_gemini_api(effective_query, resolved_lang, history, [chosen], focus=focus)
                    reply = ai_reply or _format_scheme(chosen, resolved_lang, focus=focus)
                    return {
                        "reply": reply,
                        "mode": "gemini" if ai_reply else "verified_scheme",
                        "ai_status": ai_status,
                        "active_scheme": chosen["name"],
                        "language": resolved_lang,
                    }

    # 4. Category / beneficiary group discovery
    cat_key = _detect_category_query(effective_query)
    if cat_key:
        level_filter = _detect_level_filter(effective_query)
        cat_schemes = _filter_schemes_by_category(cat_key, schemes, level_filter=level_filter)
        if cat_schemes:
            target["last_listed_scheme_ids"] = [s["id"] for s in cat_schemes[:15]]
            target.pop("last_scheme_name", None)
            target.pop("last_scheme_id", None)
            if hasattr(target, "modified"):
                target.modified = True
            ai_reply, ai_status = _call_gemini_api(
                effective_query, resolved_lang, history, cat_schemes[:12], focus="all", is_category=True
            )
            reply = ai_reply or _format_category_list(cat_key, cat_schemes, level_filter, resolved_lang)
            return {
                "reply": reply,
                "mode": "gemini" if ai_reply else "verified_scheme",
                "ai_status": ai_status,
                "active_scheme": None,
                "language": resolved_lang,
            }

    # 5. Context-aware follow-up on previously discussed scheme
    last_scheme_name = target.get("last_scheme_name")
    last_scheme_id = target.get("last_scheme_id")
    if (last_scheme_name or last_scheme_id is not None) and _is_followup(effective_query):
        prev_obj = None
        if last_scheme_id is not None:
            prev_obj = next((s for s in schemes if s["id"] == last_scheme_id), None)
        if prev_obj is None and last_scheme_name:
            prev_matches = match_schemes(str(last_scheme_name), schemes)
            if prev_matches:
                prev_obj = prev_matches[0]
        if prev_obj:
            ai_reply, ai_status = _call_gemini_api(effective_query, resolved_lang, history, [prev_obj], focus=focus)
            reply = ai_reply or _format_scheme(prev_obj, resolved_lang, focus=focus)
            return {
                "reply": reply,
                "mode": "gemini" if ai_reply else "verified_scheme",
                "ai_status": ai_status,
                "active_scheme": prev_obj["name"],
                "language": resolved_lang,
            }

    # 6. No matching scheme found — clean citizen-friendly guidance (no database-error phrasing)
    if resolved_lang == "ta":
        not_found = (
            "நீங்கள் குறிப்பிட்ட திட்டத்திற்கான பொருத்தமான விவரங்கள் கண்டறியப்படவில்லை. "
            "தயவுசெய்து 'நான் முதல்வன்', 'PM-KISAN', 'புதுமைப் பெண்' போன்ற திட்டப் பெயரையோ, "
            "அல்லது மாணவர்கள், விவசாயிகள், பெண்கள், முதியோருக்கான திட்டங்களையோ கேட்கவும்."
        )
    elif resolved_lang == "tanglish":
        not_found = (
            "Neenga ketta scheme name-ku match kidaikkala. Naan Mudhalvan, PM-KISAN, Pudhumai Penn mathiri "
            "correct scheme name sollunga, illa students, farmers, women schemes pathi kelunga."
        )
    else:
        not_found = (
            "I could not find a matching government scheme for that query. "
            "Try asking about a specific scheme (such as Naan Mudhalvan, PM-KISAN, Pudhumai Penn, or Ayushman Bharat PM-JAY), "
            "or ask for schemes for students, farmers, women, senior citizens, healthcare, or housing."
        )
    return {
        "reply": not_found,
        "mode": "unmatched",
        "ai_status": "skipped",
        "active_scheme": target.get("last_scheme_name"),
        "language": resolved_lang,
    }


def process_chat_message(
    message: str,
    session_state: dict | None = None,
    db_path: str | None = None,
    lang: str | None = None,
) -> str:
    """Main entry point returning the reply text string."""
    result = process_chat_message_detailed(
        message=message,
        session_state=session_state,
        db_path=db_path,
        lang=lang,
    )
    return result["reply"]


def get_chat_history(session_state: dict | None = None) -> list[dict]:
    """Return stored chat history list from session."""
    target = session_state if session_state is not None else flask_session
    return _get_or_init_history(target)


def clear_chat_session(session_state: dict | None = None) -> None:
    """Clear chatbot conversation history and active scheme context."""
    target = session_state if session_state is not None else flask_session
    sid = target.pop("_chat_sid", None)
    if isinstance(sid, str) and sid:
        with _CHAT_LOCK:
            _CHAT_HISTORIES.pop(sid, None)
    target.pop("last_scheme_name", None)
    target.pop("last_scheme_id", None)
    target.pop("last_listed_scheme_ids", None)
    target.pop("chat_history", None)
    if hasattr(target, "modified"):
        target.modified = True


def send_chat_message_detailed(
    message: str,
    session_state: dict | None = None,
    db_path: str | None = None,
    lang: str | None = None,
) -> dict:
    """Send message, record history, and return full structured response metadata."""
    target = session_state if session_state is not None else flask_session
    result = process_chat_message_detailed(
        message=message,
        session_state=target,
        db_path=db_path,
        lang=lang,
    )
    if (message or "").strip():
        _append_history(target, str(message).strip(), result["reply"])
    return result


def send_chat_message(
    message: str,
    session_state: dict | None = None,
    db_path: str | None = None,
    lang: str | None = None,
) -> str:
    """Send message, append to session history, and return assistant reply."""
    return send_chat_message_detailed(
        message=message,
        session_state=session_state,
        db_path=db_path,
        lang=lang,
    )["reply"]