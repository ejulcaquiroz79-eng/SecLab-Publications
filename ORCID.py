import requests
import json
from utils.data_manager import load_publications, save_publications, add_entry

# -----------------------------------------------------------
# search_orcid_id(name)
# -----------------------------------------------------------
def search_orcid_id(name):
    """Busca el ORCID de un investigador usando su nombre."""
    url = "https://pub.orcid.org/v3.0/search"
    headers = {"Accept": "application/json"}
    params = {"q": name}

    try:
        response = requests.get(url, headers=headers, params=params).json()
    except Exception:
        return None

    if "result" not in response or len(response["result"]) == 0:
        return None

    try:
        return response["result"][0]["orcid-identifier"]["path"]
    except Exception:
        return None


# -----------------------------------------------------------
# get_orcid_works(orcid_id)
# -----------------------------------------------------------
def get_orcid_works(orcid_id):
    """Obtiene todas las publicaciones de un ORCID."""
    url = f"https://pub.orcid.org/v3.0/{orcid_id}/works"
    headers = {"Accept": "application/json"}

    try:
        response = requests.get(url, headers=headers).json()
    except Exception:
        return []

    if "group" not in response:
        return []

    return response["group"]


# -----------------------------------------------------------
# extract_doi_from_work(work)
# -----------------------------------------------------------
def extract_doi_from_work(work):
    """Extrae y limpia el DOI de una publicación del ORCID."""
    try:
        external_ids = work["external-ids"]["external-id"]
    except Exception:
        return None

    for ext in external_ids:
        if ext.get("external-id-type") == "doi":
            raw_doi = ext.get("external-id-value")
            if not raw_doi:
                return None

            doi = raw_doi.strip().lower()

            if "/" not in doi:
                return None

            return doi

    return None


# -----------------------------------------------------------
# get_bibtex_from_crossref(doi)
# -----------------------------------------------------------
def get_bibtex_from_crossref(doi):
    """Obtiene el BibTeX desde CrossRef usando el DOI."""
    url = f"https://api.crossref.org/works/{doi}/transform/application/x-bibtex"

    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.text
        return None
    except Exception:
        return None


# -----------------------------------------------------------
# main()
# -----------------------------------------------------------
def main():
    print("Ejecutando ORCID.py ...")

    # 1. Cargar publicaciones existentes (solo la lista)
    data = load_publications()

    # 2. Cargar lista de miembros
    with open("members.json", "r", encoding="utf-8") as f:
        members = json.load(f)

    nuevos = 0  # contador de DOIs nuevos

    # 3. Procesar cada miembro del grupo
    for member in members:
        print(f"\nBuscando ORCID para: {member}")

        orcid_id = search_orcid_id(member)
        if orcid_id is None:
            print(f"  No se encontró ORCID para {member}")
            continue

        print(f"  ORCID encontrado: {orcid_id}")

        works = get_orcid_works(orcid_id)

        for work in works:
            doi = extract_doi_from_work(work)
            if doi is None:
                continue

            bibtex = get_bibtex_from_crossref(doi)
            if bibtex is None:
                print(f"  ✗ No se pudo obtener BibTeX para DOI: {doi}")
                continue

            # add_entry ahora:
            # - evita duplicados globales
            # - formatea BibTeX
            # - corrige nombres
            # - actualiza papers.bib automáticamente
            data, added = add_entry(
                data,
                doi=doi,
                bibtex=bibtex,
                source="orcid"
            )

            if added:
                print(f"  ✓ Añadido DOI nuevo: {doi}")
                nuevos += 1
            else:
                print(f"  • DOI ya registrado, no se vuelve a guardar: {doi}")

    # 4. Guardar resultados en publications.json (con total incluido)
    save_publications(data)

    # Mensaje final
    if nuevos == 0:
        print("\nNo se añadió ningún DOI nuevo.")
    elif nuevos == 1:
        print("\nSe añadió 1 DOI nuevo.")
    else:
        print(f"\nSe añadieron {nuevos} DOIs nuevos.")

    print("\nProceso completado. Datos guardados en publications.json")


if __name__ == "__main__":
    main()

