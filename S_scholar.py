import requests
import json
from utils.data_manager import load_publications, save_publications, add_entry

# -----------------------------------------------------------
# search_author_id(name)
# -----------------------------------------------------------
def search_author_id(name):
    """Busca el authorId de un investigador en Semantic Scholar."""
    url = "https://api.semanticscholar.org/graph/v1/author/search"
    params = {"query": name, "limit": 1}

    try:
        response = requests.get(url, params=params).json()
    except Exception:
        return None

    if "data" not in response or len(response["data"]) == 0:
        return None

    return response["data"][0]["authorId"]


# -----------------------------------------------------------
# get_author_papers(author_id) — CON PAGINACIÓN
# -----------------------------------------------------------
def get_author_papers(author_id):
    """Obtiene TODAS las publicaciones de un autor usando paginación."""
    url = f"https://api.semanticscholar.org/graph/v1/author/{author_id}/papers"
    all_papers = []
    offset = 0
    limit = 100  # máximo permitido por la API

    while True:
        params = {
            "fields": "title,externalIds,paperId",
            "limit": limit,
            "offset": offset
        }

        try:
            response = requests.get(url, params=params).json()
        except Exception:
            break

        data = response.get("data", [])
        if not data:
            break  # no hay más páginas

        all_papers.extend(data)

        # Si recibimos menos de 100, ya no hay más páginas
        if len(data) < limit:
            break

        offset += limit  # avanzar a la siguiente página

    return all_papers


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
    print("Ejecutando S_scholar.py ...")

    # 1. Cargar publicaciones existentes (solo la lista)
    data = load_publications()

    # 2. Cargar lista de miembros
    with open("members.json", "r", encoding="utf-8") as f:
        members = json.load(f)

    nuevos = 0  # contador de DOIs nuevos

    # 3. Procesar cada miembro del grupo
    for member in members:
        print(f"\nBuscando autor: {member}")

        author_id = search_author_id(member)
        if author_id is None:
            print(f"  No se encontró authorId para {member}")
            continue

        print(f"  authorId encontrado: {author_id}")

        papers = get_author_papers(author_id)
        print(f"  Publicaciones encontradas: {len(papers)}")

        for paper in papers:
            external_ids = paper.get("externalIds", {})
            doi = external_ids.get("DOI")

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
                source="semantic_scholar"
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

