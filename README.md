# SecLab Publications Extractor

Este proyecto automatiza la extracción, normalización y almacenamiento de publicaciones científicas del equipo SecLab utilizando dos fuentes principales:

- Semantic Scholar
- ORCID

El sistema genera un archivo `publications.json` con entradas estructuradas que incluyen:

- DOI
- BibTeX completo
- Fuente de origen (Semantic Scholar u ORCID)

---

## 🎯 Objetivo del proyecto

Facilitar la recopilación automática de publicaciones científicas para:

- Evaluaciones académicas
- Informes de investigación
- Gestión de producción científica
- Integración con dashboards o sistemas externos

---

## 📁 Estructura del proyecto

```
seclab_publications/
├── S_scholar.py          # Extracción desde Semantic Scholar
├── ORCID.py              # Extracción desde ORCID
├── members.json          # Lista de investigadores a consultar
├── publications.json     # Archivo generado con todas las publicaciones
├── utils/
│   └── data_manager.py   # Gestión del JSON y utilidades
└── README.md             # Documentación del proyecto
```

---

## ⚙️ Requisitos

- Python 3.8+
- Librerías:
  - requests

Instalación:

```
pip install requests
```

---

## 🚀 Uso

### 1. Ejecutar extracción desde Semantic Scholar

```
python3 S_scholar.py
```

### 2. Ejecutar extracción desde ORCID

```
python3 ORCID.py
```

Ambos scripts actualizan automáticamente `publications.json`.

---

## 📌 Formato de salida

Cada entrada del JSON tiene esta estructura:

```
{
    "doi": "10.xxxx/xxxx",
    "bibtex": "@article{...}",
    "source": ["semantic_scholar"]
}
```

Si un DOI aparece en ambas plataformas, se generan **dos entradas**, como requiere el proyecto.

---

## 👤 Autor

Proyecto desarrollado por **Jair Julca Quiroz** 
Universidad Politécnica de Madrid 

---

## 📄 Licencia

Uso académico y educativo.
