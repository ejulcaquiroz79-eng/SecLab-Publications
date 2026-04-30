##SecLab Publications Extractor

Este proyecto automatiza la extracción, normalización y consolidación de publicaciones científicas del equipo SecLab utilizando dos fuentes principales:

- **Semantic Scholar**
- **ORCID**

El sistema genera dos archivos clave:

- `publications.json` → Base de datos estructurada de publicaciones
- `papers.bib` → Archivo BibTeX consolidado, limpio y sin duplicados

---

## 🎯 Objetivo del proyecto

Facilitar la recopilación automática de publicaciones científicas para:

- Evaluaciones académicas
- Informes de investigación
- Gestión de producción científica
- Integración con dashboards o sistemas externos
- Generación automática de BibTeX para artículos, tesis o memorias

---

## ✨ Características avanzadas

- **Detección global de duplicados por DOI**  
  Cada DOI se almacena **solo una vez**, independientemente de la fuente.

- **Formateo automático del BibTeX**  
  El sistema limpia, normaliza y reestructura el BibTeX en múltiples líneas.

- **Corrección automática de nombres**  
  Se corrigen tildes y variantes comunes en los autores del SecLab.

- **Generación automática de `papers.bib`**  
  Cada ejecución de los scripts actualiza el archivo con todas las entradas BibTeX.

- **Integración con Semantic Scholar y ORCID**  
  Se combinan ambas fuentes para obtener la mayor cobertura posible.

- **Normalización de DOIs**  
  Se convierten a minúsculas y se eliminan caracteres extraños.

---

## 📁 Estructura del proyecto

```
seclab_publications/
├── S_scholar.py          # Extracción desde Semantic Scholar
├── ORCID.py              # Extracción desde ORCID
├── members.json          # Lista de investigadores a consultar
├── publications.json     # Base de datos consolidada (generada automáticamente)
├── papers.bib            # Archivo BibTeX generado automáticamente
├── utils/
│   └── data_manager.py   # Gestión de duplicados, BibTeX y almacenamiento
└── README.md             # Documentación del proyecto
```

---

## ⚙️ Requisitos

- Python 3.8+
- Librerías:
  - `requests`

Instalación:

```bash
pip install requests
```

---

## 🚀 Uso

### 1. Ejecutar extracción desde Semantic Scholar

```bash
python3 S_scholar.py
```

### 2. Ejecutar extracción desde ORCID

```bash
python3 ORCID.py
```

Ambos scripts:

- Actualizan `publications.json`
- Regeneran `papers.bib`
- Evitan duplicados globales
- Formatean y corrigen BibTeX automáticamente

---

## 📌 Formato de salida

### `publications.json`

El archivo tiene esta estructura:

```json
{
    "total": 123,
    "publications": [
        {
            "doi": "10.xxxx/xxxx",
            "bibtex": "@article{...}",
            "_source": "semantic_scholar"
        }
    ]
}
```

### `papers.bib`

Contiene **todas** las entradas BibTeX, una debajo de otra, sin duplicados:

```
@article{clave_2024,
    title={...},
    author={...},
    ...
}

@inproceedings{clave_2023,
    title={...},
    author={...},
    ...
}
```

---

## 📄 papers.bib

Este archivo se genera automáticamente cada vez que se ejecuta `S_scholar.py` u `ORCID.py`.

Incluye:

- Todas las publicaciones del SecLab
- BibTeX limpio y normalizado
- Correcciones de nombres
- Sin duplicados

Es el archivo final que se puede usar directamente en LaTeX.

---

## 👤 Autor

Proyecto desarrollado por **Edinson Jair Julca Quiroz**  
Universidad Politécnica de Madrid  

---

## 📄 Licencia

Uso académico y educativo.
