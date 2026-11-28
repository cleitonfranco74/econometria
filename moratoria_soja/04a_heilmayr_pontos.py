"""Extrai da amostra de pontos de Heilmayr et al. (2020, Nature Food; Harvard Dataverse doi:10.7910/DVN/LE42B1, wide.csv, 1,1 GB)
as colunas usadas na estimação por aptidão à soja. Lê o arquivo em fluxo (stdin) e grava dados/processados/pontos_aptidao.csv.gz.
Uso: curl -sL https://dataverse.harvard.edu/api/access/datafile/6699396 | python 04a_heilmayr_pontos.py"""
import sys, pandas as pd
cols = ['mb2_y_defor', 'mb2_for_2000', 'mb2_vfor_2000', 'biome', 'legal_amazon', 'suit', 'GAEZsuit', 'municcode', 'pa', 'dist_amb',
        'a_soy_2000', 'a_soy_2006', 'a_soy_2017']
parts = []
for ch in pd.read_csv(sys.stdin, usecols=cols, chunksize=2_000_000, low_memory=False):
    ch = ch[ch.mb2_vfor_2000 == 1]  # só pontos com vegetação nativa em 2000 (em risco de desmatamento)
    parts.append(ch.astype({c: 'float32' for c in ['dist_amb', 'GAEZsuit', 'mb2_y_defor', 'suit']}))
    print(sum(len(p) for p in parts), file=sys.stderr, flush=True)
pd.concat(parts).to_csv('dados/processados/pontos_aptidao.csv.gz', index=False)
