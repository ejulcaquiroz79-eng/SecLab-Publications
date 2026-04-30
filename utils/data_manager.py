import json
import os

PUBLICATIONS_FILE = "publications.json"

_seen = {
    "semantic_scholar": set(),
    "orcid": set()
}

# -----------------------------------------------------------
# load_publications()
# -----------------------------------------------------------
def load_publications():
    if os.path.exists(PUBLICATIONS_FILE):
        with open(PUBLICATIONS_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)

        # Si el archivo ya está en formato nuevo:
        if isinstance(raw, dict) and "publications" in raw:
            data = raw["publications"]
        else:
            # Formato viejo: lista directa
            data = raw

        # Normalizar DOIs y reconstruir _seen
        for entry in data:
            doi = entry.get("doi")
            src = entry.get("_source", "unknown")

            if doi:
                doi_norm = doi.strip().lower()
                entry["doi"] = doi_norm

                if src in _seen:
                    _seen[src].add(doi_norm)

        return data

    return []

# -----------------------------------------------------------
# repair_publications()
# -----------------------------------------------------------
def repair_publications(data):
    repaired = []
    seen = {
        "semantic_scholar": set(),
        "orcid": set(),
        "unknown": set()
    }

    for entry in data:
        doi = entry.get("doi")
        bibtex = entry.get("bibtex")
        source = entry.get("_source", "unknown")

        # Normalizar DOI
        if doi:
            doi = doi.strip().lower()

        # Normalizar fuente
        if source not in seen:
            source = "unknown"

        # Evitar duplicados por fuente
        if doi in seen[source]:
            continue

        seen[source].add(doi)

        # Reparar caracteres rotos comunes en BibTeX
        if bibtex:
            bibtex = (
                bibtex.replace("â€“", "–")
                      .replace("â€”", "—")
                      .replace("â€™", "’")
                      .replace("â€œ", "“")
                      .replace("â€", "”")
                      .replace("â€˜", "‘")
                      .replace("â€¢", "•")
            )

        repaired.append({
            "doi": doi,
            "bibtex": bibtex,
            "_source": source
        })

    return repaired

# -----------------------------------------------------------
# save_publications()
# -----------------------------------------------------------
def save_publications(data):
    # Reparar antes de guardar
    data = repair_publications(data)

    wrapper = {
        "total": len(data),
        "publications": data
    }

    with open(PUBLICATIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(wrapper, f, indent=4, ensure_ascii=False)

# -----------------------------------------------------------
# add_entry()
# -----------------------------------------------------------
def add_entry(data, doi, bibtex, source):

    # Normalizar DOI SIEMPRE
    doi_norm = doi.strip().lower()

    # Evitar duplicados entre ejecuciones
    if doi_norm in _seen[source]:
        return data, False

    # Registrar DOI como visto por esta fuente
    _seen[source].add(doi_norm)

    # Crear entrada con _source
    new_entry = {
        "doi": doi_norm,
        "bibtex": bibtex,
        "_source": source
    }

    data.append(new_entry)

    return data, True

