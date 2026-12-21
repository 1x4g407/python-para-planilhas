"""
compara-col-A-B.py — compara as colunas de dois arquivos de planilha (A e B).

Snippet genérico e reutilizável: lê somente o cabeçalho de cada arquivo
(.csv, .tsv, .txt delimitado, .xlsx ou .xlsm) e mostra:
  - se as colunas são exatamente iguais (mesmos nomes, mesma ordem);
  - colunas que só existem em A;
  - colunas que só existem em B;
  - colunas comuns em posições diferentes;
  - colunas duplicadas dentro de cada arquivo.

Uso:
    python compara-col-A-B.py arquivoA.csv arquivoB.csv
    python compara-col-A-B.py arquivoA.xlsx arquivoB.csv --aba JIRA
    python compara-col-A-B.py A.csv B.csv            # gera comparacao-colunas.log
    python compara-col-A-B.py A.csv B.csv --log outro.log
    python compara-col-A-B.py A.csv B.csv --sem-log  # não gera log

O arquivo de log registra data/hora, arquivos, resultado e alertas no
formato "alerta! coluna em A e não em B: Col1, Col2" (e o inverso).

Somente biblioteca padrão para CSV/TSV. Para .xlsx/.xlsm usa openpyxl,
se estiver instalado (pip install openpyxl). Não altera os arquivos.

Código de saída: 0 = colunas iguais; 1 = colunas diferentes; 2 = erro.
"""
import argparse
import csv
import os
import sys
from collections import Counter
from datetime import datetime


def ler_cabecalho_csv(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        amostra = f.read(8192)
        f.seek(0)
        try:
            dialeto = csv.Sniffer().sniff(amostra, delimiters=",;\t|")
        except csv.Error:
            dialeto = csv.excel
        leitor = csv.reader(f, dialeto)
        for linha in leitor:
            if any(celula.strip() for celula in linha):
                return [celula.strip() for celula in linha]
    return []


def ler_cabecalho_xlsx(caminho, aba=None):
    try:
        import openpyxl
    except ImportError:
        raise SystemExit(
            "Para ler .xlsx/.xlsm instale o openpyxl: pip install openpyxl"
        )
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    ws = wb[aba] if aba else wb.worksheets[0]
    for linha in ws.iter_rows(values_only=True):
        if linha and any(celula is not None and str(celula).strip() for celula in linha):
            return ["" if c is None else str(c).strip() for c in linha]
    return []


def ler_cabecalho(caminho, aba=None):
    ext = os.path.splitext(caminho)[1].lower()
    if ext in (".xlsx", ".xlsm"):
        return ler_cabecalho_xlsx(caminho, aba)
    return ler_cabecalho_csv(caminho)


def comparar(colunas_a, colunas_b):
    """Retorna dict com o resultado da comparação (função pura, reutilizável)."""
    pos_a = {nome: i + 1 for i, nome in enumerate(colunas_a)}
    pos_b = {nome: i + 1 for i, nome in enumerate(colunas_b)}
    so_a = [c for c in colunas_a if c not in pos_b]
    so_b = [c for c in colunas_b if c not in pos_a]
    ordem_diferente = [
        (c, pos_a[c], pos_b[c])
        for c in colunas_a
        if c in pos_b and pos_a[c] != pos_b[c]
    ]
    duplicadas_a = [c for c, n in Counter(colunas_a).items() if n > 1]
    duplicadas_b = [c for c, n in Counter(colunas_b).items() if n > 1]
    return {
        "iguais": colunas_a == colunas_b,
        "so_em_a": so_a,
        "so_em_b": so_b,
        "ordem_diferente": ordem_diferente,
        "duplicadas_a": duplicadas_a,
        "duplicadas_b": duplicadas_b,
    }


def relatorio(nome_a, colunas_a, nome_b, colunas_b, resultado):
    linhas = []
    linhas.append(f"A: {nome_a} ({len(colunas_a)} colunas)")
    linhas.append(f"B: {nome_b} ({len(colunas_b)} colunas)")
    if resultado["iguais"]:
        linhas.append("RESULTADO: colunas IGUAIS (mesmos nomes, mesma ordem).")
    else:
        linhas.append("RESULTADO: colunas DIFERENTES.")
    if resultado["so_em_a"]:
        linhas.append("alerta! coluna em A e não em B: "
                      + ", ".join(resultado["so_em_a"]))
    if resultado["so_em_b"]:
        linhas.append("alerta! coluna em B e não em A: "
                      + ", ".join(resultado["so_em_b"]))
    if resultado["ordem_diferente"]:
        linhas.append("Comuns em posições diferentes (coluna: posição em A -> posição em B):")
        for nome, pa, pb in resultado["ordem_diferente"]:
            linhas.append(f"  - {nome}: {pa} -> {pb}")
    if resultado["duplicadas_a"]:
        linhas.append(f"Duplicadas em A: {resultado['duplicadas_a']}")
    if resultado["duplicadas_b"]:
        linhas.append(f"Duplicadas em B: {resultado['duplicadas_b']}")
    return "\n".join(linhas)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compara as colunas (cabeçalhos) de dois arquivos A e B."
    )
    parser.add_argument("arquivo_a", help="primeiro arquivo (.csv, .tsv, .xlsx...)")
    parser.add_argument("arquivo_b", help="segundo arquivo (.csv, .tsv, .xlsx...)")
    parser.add_argument("--aba", default=None,
                        help="aba a ler nos arquivos .xlsx (padrão: primeira)")
    parser.add_argument("--log", default="comparacao-colunas.log",
                        help="arquivo de log (padrão: comparacao-colunas.log)")
    parser.add_argument("--sem-log", action="store_true",
                        help="não gerar arquivo de log")
    args = parser.parse_args(argv)

    for caminho in (args.arquivo_a, args.arquivo_b):
        if not os.path.exists(caminho):
            print(f"Arquivo não encontrado: {caminho}")
            return 2

    colunas_a = ler_cabecalho(args.arquivo_a, args.aba)
    colunas_b = ler_cabecalho(args.arquivo_b, args.aba)
    resultado = comparar(colunas_a, colunas_b)
    texto = relatorio(
        os.path.basename(args.arquivo_a), colunas_a,
        os.path.basename(args.arquivo_b), colunas_b, resultado,
    )
    print(texto)

    if not args.sem_log:
        with open(args.log, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().isoformat(timespec='seconds')} | "
                    f"{'IGUAIS' if resultado['iguais'] else 'DIFERENTES'} | "
                    f"A={args.arquivo_a} ({len(colunas_a)} colunas) | "
                    f"B={args.arquivo_b} ({len(colunas_b)} colunas)\n")
            if resultado["so_em_a"]:
                f.write("alerta! coluna em A e não em B: "
                        + ", ".join(resultado["so_em_a"]) + "\n")
            if resultado["so_em_b"]:
                f.write("alerta! coluna em B e não em A: "
                        + ", ".join(resultado["so_em_b"]) + "\n")
            if resultado["ordem_diferente"]:
                f.write("alerta! colunas em ordem diferente: "
                        + ", ".join(f"{nome} ({pa} -> {pb})"
                                    for nome, pa, pb in resultado["ordem_diferente"])
                        + "\n")
            if resultado["duplicadas_a"]:
                f.write("alerta! coluna duplicada em A: "
                        + ", ".join(resultado["duplicadas_a"]) + "\n")
            if resultado["duplicadas_b"]:
                f.write("alerta! coluna duplicada em B: "
                        + ", ".join(resultado["duplicadas_b"]) + "\n")
        print(f"log: {args.log}")

    return 0 if resultado["iguais"] else 1


if __name__ == "__main__":
    sys.exit(main())
