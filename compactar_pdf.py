"""Compacta um arquivo PDF, reduzindo seu tamanho.

Uso:
    python compactar_pdf.py entrada.pdf [saida.pdf] [--qualidade {baixa,media,alta}]

Se o Ghostscript (comando `gs`) estiver instalado, ele é usado para uma
compactação mais agressiva (recomprime imagens). Caso contrário, o script
usa a biblioteca `pypdf` para uma compactação mais leve (comprime apenas
os streams do PDF, sem recomprimir imagens).
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

PRESETS_GHOSTSCRIPT = {
    "baixa": "/screen",
    "media": "/ebook",
    "alta": "/printer",
}


def compactar_com_ghostscript(entrada: Path, saida: Path, qualidade: str) -> None:
    subprocess.run(
        [
            "gs",
            "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.4",
            f"-dPDFSETTINGS={PRESETS_GHOSTSCRIPT[qualidade]}",
            "-dNOPAUSE",
            "-dQUIET",
            "-dBATCH",
            f"-sOutputFile={saida}",
            str(entrada),
        ],
        check=True,
    )


def compactar_com_pypdf(entrada: Path, saida: Path) -> None:
    from pypdf import PdfReader, PdfWriter

    leitor = PdfReader(str(entrada))
    escritor = PdfWriter()

    for pagina in leitor.pages:
        escritor.add_page(pagina)

    for pagina in escritor.pages:
        pagina.compress_content_streams()

    with open(saida, "wb") as arquivo_saida:
        escritor.write(arquivo_saida)


def compactar_pdf(entrada: Path, saida: Path, qualidade: str) -> None:
    if shutil.which("gs"):
        compactar_com_ghostscript(entrada, saida, qualidade)
    else:
        compactar_com_pypdf(entrada, saida)


def main() -> None:
    parser = argparse.ArgumentParser(description="Compacta um arquivo PDF.")
    parser.add_argument("entrada", help="Caminho do arquivo PDF a ser compactado")
    parser.add_argument(
        "saida",
        nargs="?",
        help="Caminho do PDF compactado (padrão: <entrada>_compactado.pdf)",
    )
    parser.add_argument(
        "--qualidade",
        choices=PRESETS_GHOSTSCRIPT.keys(),
        default="media",
        help="Nível de compactação quando o Ghostscript está disponível (padrão: media)",
    )
    args = parser.parse_args()

    entrada = Path(args.entrada)
    if not entrada.is_file():
        sys.exit(f"Arquivo não encontrado: {entrada}")

    saida = Path(args.saida) if args.saida else entrada.with_stem(f"{entrada.stem}_compactado")

    compactar_pdf(entrada, saida, args.qualidade)

    tamanho_original = entrada.stat().st_size
    tamanho_final = saida.stat().st_size
    reducao = (1 - tamanho_final / tamanho_original) * 100 if tamanho_original else 0

    print(f"Arquivo compactado salvo em: {saida}")
    print(f"Tamanho original: {tamanho_original / 1024:.1f} KB")
    print(f"Tamanho final: {tamanho_final / 1024:.1f} KB")
    print(f"Redução: {reducao:.1f}%")


if __name__ == "__main__":
    main()
