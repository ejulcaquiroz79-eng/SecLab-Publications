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
    """Carga la configuración desde config.json (año de filtrado para papers.bib)."""
    if not os.path.exists(CONFIG_FILE):
        return {"filter_year": None}
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# -----------------------------------------------------------
# load_publications()
# -----------------------------------------------------------
def load_publications():
    """Carga publications.json y reconstruye el set de DOIs vistos."""
    global _seen_dois

    if not os.path.exists(PUBLICATIONS_FILE):
        return []

    with open(PUBLICATIONS_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)

    if isinstance(raw, dict) and "publications" in raw:
        data = raw["publications"]
    else:
        data = raw

    # Normalizar DOIs y reconstruir _seen_dois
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
    """Convierte un BibTeX en formato limpio y multilínea."""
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
    """Corrige nombres con tildes dentro del campo author."""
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
# update_papers_bib()
# -----------------------------------------------------------
def update_papers_bib(publications):
    """
    Genera papers.bib SOLO con las publicaciones del año indicado en config.json.
    El año se extrae directamente del BibTeX.
    """
    config = load_config()
    filter_year = config.get("filter_year")

    with open(PAPERS_BIB_FILE, "w", encoding="utf-8") as f:
        for entry in publications:
            bib = entry.get("bibtex", "").strip()

            # Extraer año desde el BibTeX
            match = re.search(r"year\s*=\s*[{\"]?(\d{4})", bib)
            year = int(match.group(1)) if match else None

            # Filtrar por año
            if filter_year is not None and year != filter_year:
                continue

            if bib:
                f.write(bib + "\n\n")

# -----------------------------------------------------------
# save_publications()
# -----------------------------------------------------------
def save_publications(data):
    """Guarda publications.json (sin filtrar) y actualiza papers.bib (filtrado por año)."""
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
    """Añade una entrada si el DOI no existe. Formatea y corrige BibTeX."""
    global _seen_dois

    doi_norm = doi.strip().lower()

    # Evitar duplicados globales
    if doi_norm in _seen_dois:
        return data, False

    _seen_dois.add(doi_norm)

    # Formatear BibTeX
    bibtex = format_bibtex(bibtex)

    # Corregir nombres
    bibtex = normalize_author_names(bibtex)

    # Crear entrada SIN guardar el año
    new_entry = {
        "doi": doi_norm,
        "bibtex": bibtex,
        "_source": source
    }

    data.append(new_entry)

    return data, True

