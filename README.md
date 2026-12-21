# python-para-planilhas

Snippets genéricos em Python para trabalhar com planilhas (CSV, TSV, XLSX),
pensados para reaproveitar em outros projetos. Cada arquivo é autossuficiente:
copie, ajuste os nomes dos arquivos e rode.

## Snippets

### `compara-col-A-B.py`

Compara as colunas (cabeçalhos) de dois arquivos A e B e mostra se são
exatamente iguais (mesmos nomes, mesma ordem), quais colunas só existem em
A, quais só existem em B, quais estão em posições diferentes e se há
colunas duplicadas.

```bash
python compara-col-A-B.py arquivoA.csv arquivoB.csv
python compara-col-A-B.py arquivoA.xlsx arquivoB.csv --aba JIRA
python compara-col-A-B.py A.csv B.csv            # gera comparacao-colunas.log
python compara-col-A-B.py A.csv B.csv --sem-log  # sem arquivo de log
```

- Formatos: `.csv`, `.tsv`, `.txt` delimitado (biblioteca padrão) e
  `.xlsx`/`.xlsm` (requer `pip install openpyxl`).
- Não altera os arquivos de origem; lê somente o cabeçalho.
- Gera `comparacao-colunas.log` com data/hora, resultado e alertas no
  formato `alerta! coluna em A e não em B: Col1, Col2` (e o inverso),
  além de alertas de ordem diferente e colunas duplicadas.
- Código de saída: `0` colunas iguais, `1` diferentes, `2` erro — útil
  para usar em scripts e notebooks.
- A função `comparar(colunas_a, colunas_b)` é pura e pode ser importada
  em outro código.

## Licença

Uso livre.
