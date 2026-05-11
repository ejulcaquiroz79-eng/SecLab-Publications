import json
import os
import re

PUBLICATIONS_FILE = "publications.json"
PAPERS_BIB_FILE = "papers.bib"
CONFIG_FILE = "config.json"

# DOIs ya vistos (para evitar duplicados globales)
_seen_dois = set()

# Correcciones de nombres del SecLab
AUTHOR_FIXES = {
    "Alis, Jorge Blasco": "Alís, Jorge Blasco",
    "Al{'i}s, Jorge Blasco": "Alís, Jorge Blasco",
    "Al{\\'i}s, Jorge Blasco": "Alís, Jorge Blasco",
    "Hernandez-Castro": "Hernández-Castro",
    "Garcia": "García",
    "Munoz": "Muñoz",
    "Perez": "Pérez",
    "Gonzalez": "González",
    "Lopez": "López",
    "Martinez": "Martínez"
}

# -----------------------------------------------------------
# load_config()
# -----------------------------------------------------------
def load_config():
    if not os.path.exists(CONFIG_FILE):
        return {"filter_year": None}
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# -----------------------------------------------------------
# load_publications()
# -----------------------------------------------------------
def load_publications():
    global _seen_dois

    if not os.path.exists(PUBLICATIONS_FILE):
        return []

    with open(PUBLICATIONS_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)

    data = raw["publications"] if isinstance(raw, dict) and "publications" in raw else raw

    for entry in data:
        doi = entry.get("doi")
        if doi:
            doi_norm = doi.strip().lower()
            entry["doi"] = doi_norm
            _seen_dois.add(doi_norm)

    return data

# -----------------------------------------------------------
# format_bibtex()
# -----------------------------------------------------------
def format_bibtex(bibtex_raw):
    if not bibtex_raw:
        return ""

    bib = bibtex_raw.strip()
    parts = re.split(r",(?![^{}]*\})", bib)

    formatted = []
    for i, part in enumerate(parts):
        part = part.strip()
        if i == 0:
            formatted.append(part + ",")
        elif i == len(parts) - 1:
            formatted.append("    " + part)
        else:
            formatted.append("    " + part + ",")

    if not formatted[-1].endswith("}"):
        formatted[-1] += "\n}"

    return "\n".join(formatted) + "\n"

# -----------------------------------------------------------
# normalize_author_names()
# -----------------------------------------------------------
def normalize_author_names(bibtex):
    if "author=" not in bibtex:
        return bibtex

    for wrong, correct in AUTHOR_FIXES.items():
        bibtex = bibtex.replace(wrong, correct)

    bibtex = bibtex.replace("{\\'i}", "í")
    bibtex = bibtex.replace("{\\'a}", "á")
    bibtex = bibtex.replace("{\\'e}", "é")
    bibtex = bibtex.replace("{\\'o}", "ó")
    bibtex = bibtex.replace("{\\'u}", "ú")

    return bibtex

# -----------------------------------------------------------
# normalize_pages() con soporte para eid
# -----------------------------------------------------------
def normalize_pages(bibtex):
    """
    Limpia el campo pages={} dentro del BibTeX:
    - Corrige guiones corruptos (â€“ → – → -)
    - Convierte rangos válidos
    - Acepta páginas reales (0–1000)
    - Si pages > 1000 → se elimina y se convierte en eid={...}
    """
    match = re.search(r"pages\s*=\s*[{\"]([^}\"]+)", bibtex)
    if not match:
        return bibtex

    pages_raw = match.group(1)

    # 1. Corregir caracteres corruptos
    pages = pages_raw.replace("â€“", "-").replace("–", "-").replace("—", "-")
    pages = pages.strip()

    eid_value = None  # Para guardar número de artículo si aplica

    # 2. Rango tipo "12-34"
    if "-" in pages:
        start, end = pages.split("-", 1)
        if start.isdigit() and end.isdigit():
            start_i = int(start)
            end_i = int(end)

            # Rango válido
            if 0 <= start_i <= 1000 and 0 <= end_i <= 1000:
                pages = f"{start_i}-{end_i}"
            else:
                pages = None
        else:
            pages = None

    # 3. Número único
    elif pages.isdigit():
        num = int(pages)

        # Página válida
        if 0 <= num <= 1000:
            pages = str(num)
        else:
            # Número de artículo → convertir a eid
            eid_value = pages
            pages = None

    else:
        pages = None

    # 4. Eliminar campo pages si es inválido
    if pages is None:
        bibtex = re.sub(r"pages\s*=\s*[{\"].+?[}\"],?", "", bibtex)

        # Si detectamos número de artículo → añadir eid
        if eid_value:
            bibtex = bibtex.rstrip()
            if bibtex.endswith("}"):
                bibtex = bibtex[:-1] + f",\n    eid={{{eid_value}}}\n}}"
        return bibtex

    # 5. Reemplazar valor limpio
    bibtex = re.sub(r"pages\s*=\s*[{\"].+?[}\"],?",
                    f"pages={{{pages}}}", bibtex)

    return bibtex

# -----------------------------------------------------------
# update_papers_bib()
# -----------------------------------------------------------
def update_papers_bib(publications):
    config = load_config()
    filter_year = config.get("filter_year")

    with open(PAPERS_BIB_FILE, "w", encoding="utf-8") as f:
        for entry in publications:
            bib = entry.get("bibtex", "").strip()

            match = re.search(r"year\s*=\s*[{\"]?(\d{4})", bib)
            year = int(match.group(1)) if match else None

            if filter_year is not None and year != filter_year:
                continue

            if bib:
                f.write(bib + "\n\n")

# -----------------------------------------------------------
# save_publications()
# -----------------------------------------------------------
def save_publications(data):
    wrapper = {
        "total": len(data),
        "publications": data
    }

    with open(PUBLICATIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(wrapper, f, indent=4, ensure_ascii=False)

    update_papers_bib(data)

# -----------------------------------------------------------
# add_entry()
# -----------------------------------------------------------
def add_entry(data, doi, bibtex, source):
    global _seen_dois

    doi_norm = doi.strip().lower()

    if doi_norm in _seen_dois:
        return data, False

    _seen_dois.add(doi_norm)

    bibtex = format_bibtex(bibtex)
    bibtex = normalize_author_names(bibtex)
    bibtex = normalize_pages(bibtex)

    new_entry = {
        "doi": doi_norm,
        "bibtex": bibtex,
        "_source": source
    }

    data.append(new_entry)

    return data, True

