# docx-paragraph-replacer

Herramienta CLI dockerizada para reemplazar un párrafo de `documento1.docx`
con otro párrafo tomado de `documento2.docx`, generando `documento3.docx`
**sin modificar ninguno de los originales**.

## Estructura del proyecto

```
docx-paragraph-replacer/
├── replace_paragraph.py   # Script principal
├── requirements.txt       # Dependencias Python
├── Dockerfile             # Imagen Docker
├── docker-compose.yml     # Orquestación opcional
└── docs/                  # ← Coloca aquí tus .docx
    ├── documento1.docx
    └── documento2.docx
```

---

## Inicio rápido

### 1. Construir la imagen

```bash
docker build -t docx-paragraph-replacer .
```

### 2. Preparar documentos

Crea la carpeta `docs/` y copia tus archivos:

```bash
mkdir docs
cp /ruta/a/documento1.docx docs/
cp /ruta/a/documento2.docx docs/
```

---

## Uso

### 📋 Listar párrafos de un documento

Antes de reemplazar, inspecciona los párrafos numerados de cada documento:

```bash
docker run --rm -v "$(pwd)/docs:/docs" docx-paragraph-replacer \
    --list /docs/documento1.docx

docker run --rm -v "$(pwd)/docs:/docs" docx-paragraph-replacer \
    --list /docs/documento2.docx
```

Salida ejemplo:
```
────────────────────────────────────────────────────────────
Párrafos en: /docs/documento1.docx
────────────────────────────────────────────────────────────
[  0] [Heading 1]  'Introducción'
[  1] [Normal]     'Este es el primer párrafo del documento.'
[  2] [Normal]     'Aquí está el párrafo que quiero reemplazar.'
[  3] [Normal]     'Conclusión del documento.'
────────────────────────────────────────────────────────────
```

---

### 🔄 Reemplazar por texto de búsqueda

Busca el párrafo que contenga cierto texto en doc1 y lo reemplaza
con el párrafo de índice N en doc2:

```bash
docker run --rm -v "$(pwd)/docs:/docs" docx-paragraph-replacer \
    --doc1    /docs/documento1.docx \
    --doc2    /docs/documento2.docx \
    --output  /docs/documento3.docx \
    --search  "párrafo que quiero reemplazar" \
    --replace-index 1
```

---

### 🔢 Reemplazar por índice numérico

Usa los índices obtenidos con `--list`:

```bash
docker run --rm -v "$(pwd)/docs:/docs" docx-paragraph-replacer \
    --doc1          /docs/documento1.docx \
    --doc2          /docs/documento2.docx \
    --output        /docs/documento3.docx \
    --doc1-index    2 \
    --replace-index 0
```

---

### Con docker compose

```bash
# Construir
docker compose build

# Listar párrafos
docker compose run --rm docx-replacer --list /docs/documento1.docx

# Reemplazar
docker compose run --rm docx-replacer \
    --doc1 /docs/documento1.docx \
    --doc2 /docs/documento2.docx \
    --output /docs/documento3.docx \
    --doc1-index 2 \
    --replace-index 0
```

---

## Sin Docker (entorno local)

```bash
pip install -r requirements.txt

# Listar párrafos
python replace_paragraph.py --list documento1.docx

# Reemplazar
python replace_paragraph.py \
    --doc1 documento1.docx \
    --doc2 documento2.docx \
    --output documento3.docx \
    --search "texto a buscar" \
    --replace-index 0
```

---

## Argumentos completos

| Argumento          | Descripción                                              |
|--------------------|----------------------------------------------------------|
| `--list DOCX`      | Lista párrafos numerados del documento y sale            |
| `--doc1 PATH`      | Documento base (origen del reemplazo)                    |
| `--doc2 PATH`      | Documento con el párrafo nuevo                           |
| `--output PATH`    | Ruta del documento resultante (default: `documento3.docx`) |
| `--search TEXTO`   | Texto parcial del párrafo a reemplazar en doc1           |
| `--doc1-index N`   | Índice (0-based) del párrafo a reemplazar en doc1        |
| `--replace-index N`| Índice (0-based) del párrafo en doc2 a usar (default: 0) |

> **Nota:** `--search` y `--doc1-index` son mutuamente excluyentes; usa uno de los dos.

---

## Comportamiento del reemplazo

- El párrafo de doc2 se copia con **todo su formato** (fuente, negrita, color, estilo de párrafo, etc.).
- Los documentos originales (`doc1`, `doc2`) **nunca se modifican en disco**.
- El documento de salida (`doc3`) hereda toda la estructura de `doc1` excepto el párrafo reemplazado.
