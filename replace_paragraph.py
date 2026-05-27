#!/usr/bin/env python3
"""
docx-paragraph-replacer
========================
Reemplaza un párrafo de documento1.docx con uno de documento2.docx
y guarda el resultado en documento3.docx sin modificar los originales.

Uso:
    python replace_paragraph.py \
        --doc1 documento1.docx \
        --doc2 documento2.docx \
        --output documento3.docx \
        --search "texto a buscar en doc1" \
        --replace-index 0          # índice del párrafo en doc2 (0-based)

    # O usando índice del párrafo en doc1:
    python replace_paragraph.py \
        --doc1 documento1.docx \
        --doc2 documento2.docx \
        --output documento3.docx \
        --doc1-index 2 \
        --replace-index 0

    # Listar párrafos de un documento:
    python replace_paragraph.py --list documento1.docx
"""

import argparse
import copy
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def get_paragraph_text(paragraph) -> str:
    """Devuelve el texto plano de un párrafo."""
    return "".join(run.text for run in paragraph.runs)


def list_paragraphs(doc_path: str) -> None:
    """Imprime todos los párrafos numerados de un documento."""
    doc = Document(doc_path)
    print(f"\n{'─'*60}")
    print(f"Párrafos en: {doc_path}")
    print(f"{'─'*60}")
    for i, para in enumerate(doc.paragraphs):
        text = get_paragraph_text(para).strip()
        style = para.style.name
        preview = text[:80] + ("…" if len(text) > 80 else "")
        print(f"[{i:3d}] [{style}]  {preview!r}")
    print(f"{'─'*60}\n")


def copy_paragraph_format(src_para, dst_para) -> None:
    """
    Copia el formato a nivel de párrafo (pPr) del párrafo fuente al destino.
    Preserva el estilo del párrafo de doc2.
    """
    # Copiar el XML de propiedades del párrafo completo
    src_pPr = src_para._p.find(qn("w:pPr"))
    dst_pPr = dst_para._p.find(qn("w:pPr"))

    if src_pPr is not None:
        new_pPr = copy.deepcopy(src_pPr)
        if dst_pPr is not None:
            dst_para._p.replace(dst_pPr, new_pPr)
        else:
            dst_para._p.insert(0, new_pPr)


def replace_paragraph_xml(target_para, source_para) -> None:
    """
    Reemplaza el contenido XML del párrafo destino con el del párrafo fuente.
    Esto preserva todo el formato (negrita, cursiva, color, estilo, etc.)
    del párrafo origen (doc2).
    """
    target_p = target_para._p
    source_p = copy.deepcopy(source_para._p)

    # Reemplazar el elemento XML completo conservando la referencia del padre
    parent = target_p.getparent()
    idx = list(parent).index(target_p)
    parent.remove(target_p)
    parent.insert(idx, source_p)


def find_paragraph_by_text(doc, search_text: str):
    """
    Busca el primer párrafo cuyo texto contenga search_text (case-insensitive).
    Retorna (índice, párrafo) o (None, None) si no se encuentra.
    """
    search_lower = search_text.lower()
    for i, para in enumerate(doc.paragraphs):
        if search_lower in get_paragraph_text(para).lower():
            return i, para
    return None, None


# ─────────────────────────────────────────────
# Lógica principal
# ─────────────────────────────────────────────

def replace_paragraph(
    doc1_path: str,
    doc2_path: str,
    output_path: str,
    doc1_index: int | None = None,
    search_text: str | None = None,
    replace_index: int = 0,
) -> None:
    """
    Abre doc1 y doc2, reemplaza un párrafo de doc1 con uno de doc2,
    y guarda el resultado en output_path.
    Ninguno de los documentos originales es modificado.
    """
    doc1 = Document(doc1_path)
    doc2 = Document(doc2_path)

    paragraphs1 = doc1.paragraphs
    paragraphs2 = doc2.paragraphs

    # ── Determinar párrafo objetivo en doc1 ──
    if search_text is not None:
        idx1, target_para = find_paragraph_by_text(doc1, search_text)
        if target_para is None:
            print(f"[ERROR] No se encontró ningún párrafo con el texto: {search_text!r}")
            sys.exit(1)
        print(f"[INFO] Párrafo encontrado en doc1 → índice {idx1}: {get_paragraph_text(target_para)[:60]!r}")
    elif doc1_index is not None:
        if doc1_index < 0 or doc1_index >= len(paragraphs1):
            print(f"[ERROR] --doc1-index {doc1_index} fuera de rango (doc1 tiene {len(paragraphs1)} párrafos)")
            sys.exit(1)
        target_para = paragraphs1[doc1_index]
        print(f"[INFO] Párrafo objetivo en doc1 [{doc1_index}]: {get_paragraph_text(target_para)[:60]!r}")
    else:
        print("[ERROR] Debes indicar --search o --doc1-index")
        sys.exit(1)

    # ── Determinar párrafo fuente en doc2 ──
    if replace_index < 0 or replace_index >= len(paragraphs2):
        print(f"[ERROR] --replace-index {replace_index} fuera de rango (doc2 tiene {len(paragraphs2)} párrafos)")
        sys.exit(1)
    source_para = paragraphs2[replace_index]
    print(f"[INFO] Párrafo fuente en doc2  [{replace_index}]: {get_paragraph_text(source_para)[:60]!r}")

    # ── Realizar el reemplazo (en memoria, doc1 no se toca en disco) ──
    replace_paragraph_xml(target_para, source_para)

    # ── Guardar como documento 3 ──
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    doc1.save(str(output))
    print(f"\n[OK] Documento guardado en: {output.resolve()}\n")


# ─────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Reemplaza un párrafo de doc1 con uno de doc2 y guarda en doc3.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--list",
        metavar="DOCX",
        help="Lista los párrafos numerados del documento indicado y sale.",
    )
    parser.add_argument("--doc1", metavar="PATH", help="Documento base (origen)")
    parser.add_argument("--doc2", metavar="PATH", help="Documento con el párrafo de reemplazo")
    parser.add_argument("--output", metavar="PATH", default="documento3.docx", help="Documento de salida (default: documento3.docx)")
    parser.add_argument(
        "--search",
        metavar="TEXTO",
        help="Texto (parcial) del párrafo a reemplazar en doc1",
    )
    parser.add_argument(
        "--doc1-index",
        metavar="N",
        type=int,
        help="Índice (0-based) del párrafo a reemplazar en doc1",
    )
    parser.add_argument(
        "--replace-index",
        metavar="N",
        type=int,
        default=0,
        help="Índice (0-based) del párrafo en doc2 que se usará como reemplazo (default: 0)",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # Modo listado
    if args.list:
        if not Path(args.list).exists():
            print(f"[ERROR] Archivo no encontrado: {args.list}")
            sys.exit(1)
        list_paragraphs(args.list)
        return

    # Modo reemplazo: validar argumentos obligatorios
    missing = [f for f, v in [("--doc1", args.doc1), ("--doc2", args.doc2)] if not v]
    if missing:
        parser.error(f"Faltan argumentos obligatorios: {', '.join(missing)}")

    if args.search is None and args.doc1_index is None:
        parser.error("Debes indicar --search <texto> o --doc1-index <N>")

    for label, path in [("--doc1", args.doc1), ("--doc2", args.doc2)]:
        if not Path(path).exists():
            print(f"[ERROR] Archivo no encontrado ({label}): {path}")
            sys.exit(1)

    replace_paragraph(
        doc1_path=args.doc1,
        doc2_path=args.doc2,
        output_path=args.output,
        doc1_index=args.doc1_index,
        search_text=args.search,
        replace_index=args.replace_index,
    )


if __name__ == "__main__":
    main()
