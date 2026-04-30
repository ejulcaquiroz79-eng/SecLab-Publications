import json
import os
import re

PUBLICATIONS_FILE = "publications.json"
PAPERS_BIB_FILE = "papers.bib"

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

    # Quitar espacios basura
    bib = bibtex_raw.strip()

    # Separar por comas que cierran un campo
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

    # Asegurar cierre en línea propia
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

    # Correcciones LaTeX comunes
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
    """Genera o actualiza papers.bib con todos los BibTeX."""
    with open(PAPERS_BIB_FILE, "w", encoding="utf-8") as f:
        for entry in publications:
            bib = entry.get("bibtex", "").strip()
            if bib:
                f.write(bib + "\n\n")


# -----------------------------------------------------------
# save_publications()
# -----------------------------------------------------------
def save_publications(data):
    """Guarda publications.json y actualiza papers.bib."""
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

    # 1. Evitar duplicados globales
    if doi_norm in _seen_dois:
        return data, False

    _seen_dois.add(doi_norm)

    # 2. Formatear BibTeX
    bibtex = format_bibtex(bibtex)

    # 3. Corregir nombres
    bibtex = normalize_author_names(bibtex)

    # 4. Crear entrada
    new_entry = {
        "doi": doi_norm,
        "bibtex": bibtex,
        "_source": source
    }

    data.append(new_entry)

    return data, True

