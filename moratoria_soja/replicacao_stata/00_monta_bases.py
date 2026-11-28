"""Monta as bases em Stata (.dta, versão 118) usadas por replicacao.do, a partir dos arquivos de dados/processados/.
Uso (dentro de moratoria_soja/): python replicacao_stata/00_monta_bases.py
Saídas em replicacao_stata/dados/:
  mor_municipio_ano.dta   painel município x ano (MapBiomas col. 11, PAM, participações nos biomas pelos mapas IBGE 2004 e 2019)
  mor_divisa_2019.dta     painel parte do município x ano nos municípios da divisa pelo mapa de 2019 (MapBiomas col. 11)
  mor_pontos_celulas.dta  células município x parte (mapa 2004) x aptidão x área protegida x ano, a partir dos pontos de
                          Heilmayr et al. (2020): pontos desmatados no ano (y) e pontos com vegetação nativa no início do ano (risco)"""
import numpy as np, pandas as pd
from pathlib import Path
P = Path('dados/processados'); O = Path('replicacao_stata/dados'); O.mkdir(parents=True, exist_ok=True)

# participações nos biomas e grupos de municípios
b = pd.read_csv(P / 'municipios_biomas_2004_2019.csv')
for a in [2004, 2019]:
    b[f's{a}'] = b[f'amz_{a}'] / (b[f'amz_{a}'] + b[f'cer_{a}']).clip(lower=1e-9)
    b[f'div{a}'] = ((b[f'amz_{a}'] >= .05) & (b[f'cer_{a}'] >= .05)).astype('int8')
b['estavel'] = ((b.div2004 == 1) & (b.div2019 == 1) & ((b.s2004 - b.s2019).abs() < .05)).astype('int8')
b = b.rename(columns={'code_muni': 'cod_ibge'})[['cod_ibge', 's2004', 's2019', 'div2004', 'div2019', 'estavel']]

# (1) município x ano
A = pd.read_csv(P / 'painel_municipio_ano.csv')
m05 = A[A.ano.between(2003, 2005)].groupby('cod_ibge').agg(pa=('mb_pastagem_ha', 'sum'), ag=('mb_agropecuaria_ha', 'sum'))
m05['pec_mun'] = (m05.pa / m05.ag > .5).astype('int8')
cols = ['cod_ibge', 'municipio', 'uf', 'ano', 'grupo_bioma', 'sojicultor_pre', 'desmat_prim_ha', 'soja_plantada_ha', 'soja_producao_t',
        'mb_pastagem_ha', 'mb_soja_ha', 'mb_agropecuaria_ha']
M = A[cols].merge(b, on='cod_ibge', how='left').merge(m05[['pec_mun']], left_on='cod_ibge', right_index=True, how='left')
for c in ['div2004', 'div2019', 'estavel']: M[c] = M[c].fillna(0).astype('int8')
M['grupo_bioma'] = M.grupo_bioma.fillna('').astype(str)
lab_M = {'cod_ibge': 'Código IBGE do município', 'municipio': 'Município', 'uf': 'UF', 'ano': 'Ano',
         'grupo_bioma': 'Bioma do município (>=95% da área, mapa 2019) ou divisa', 'sojicultor_pre': 'Soja média >= 1.000 ha em 2001-2005 (PAM)',
         'desmat_prim_ha': 'Desmatamento de vegetação primária (ha, MapBiomas col. 11)', 'soja_plantada_ha': 'Área plantada de soja (ha, PAM)',
         'soja_producao_t': 'Produção de soja (t, PAM)', 'mb_pastagem_ha': 'Pastagem (ha, MapBiomas col. 11)', 'mb_soja_ha': 'Soja (ha, MapBiomas col. 11)',
         'mb_agropecuaria_ha': 'Agropecuária (ha, MapBiomas col. 11)', 's2004': 'Participação amazônica, mapa IBGE 2004 (Amazônia+Cerrado=1)',
         's2019': 'Participação amazônica, mapa IBGE 2019 (Amazônia+Cerrado=1)', 'div2004': 'Divisa pelo mapa 2004 (>=5% em cada bioma)',
         'div2019': 'Divisa pelo mapa 2019 (>=5% em cada bioma)', 'estavel': 'Divisa nos dois mapas e |s2004-s2019|<0,05',
         'pec_mun': 'Pecuarista: pastagem > 50% da agropecuária em 2003-2005 (município)'}
M.to_stata(O / 'mor_municipio_ano.dta', write_index=False, version=118, variable_labels=lab_M)

# (2) divisa pelo mapa de 2019 (partes do MapBiomas)
D = pd.read_csv(P / 'painel_municipio_bioma_ano.csv')
pp = D[D.ano.between(2003, 2005)].groupby('cod_ibge')[['pastagem_ha', 'agropecuaria_ha']].sum()
pp['pec_part'] = (pp.pastagem_ha / pp.agropecuaria_ha > .5).astype('int8')
D = D[['cod_ibge', 'municipio', 'uf', 'bioma', 'parte_amazonia', 'ano', 'desmat_prim_ha', 'desmat_ha', 'soja_ha', 'pastagem_ha', 'natural_ha',
       'agropecuaria_ha', 'sojicultor_pre']].merge(pp[['pec_part']], left_on='cod_ibge', right_index=True).merge(b[['cod_ibge', 'estavel']], on='cod_ibge', how='left')
D['estavel'] = D.estavel.fillna(0).astype('int8')
lab_D = {'cod_ibge': 'Código IBGE do município', 'municipio': 'Município', 'uf': 'UF', 'bioma': 'Parte do município (mapa 2019)',
         'parte_amazonia': 'Parte amazônica (mapa 2019)', 'ano': 'Ano', 'desmat_prim_ha': 'Desmatamento primário na parte (ha)',
         'desmat_ha': 'Desmatamento total na parte (ha)', 'soja_ha': 'Soja na parte (ha)', 'pastagem_ha': 'Pastagem na parte (ha)',
         'natural_ha': 'Vegetação natural na parte (ha)', 'agropecuaria_ha': 'Agropecuária na parte (ha)',
         'sojicultor_pre': 'Soja média >= 1.000 ha em 2001-2005 (PAM)', 'pec_part': 'Pecuarista: pastagem > 50% da agropecuária (2 partes), 2003-05',
         'estavel': 'Divisa nos dois mapas e |s2004-s2019|<0,05'}
D.to_stata(O / 'mor_divisa_2019.dta', write_index=False, version=118, variable_labels=lab_D)

# (3) células dos pontos de Heilmayr et al. (2020)
p = pd.read_csv(P / 'pontos_aptidao.csv.gz').dropna(subset=['municcode'])
p['apto'] = np.where(p.suit.isna(), -1, (p.suit >= 1).astype(int))
p['pa'] = p.pa.fillna(0).astype(int)
rows = []
for (m, am, ap, pa_), s in p.groupby(['municcode', 'biome', 'apto', 'pa']):
    dy = s.mb2_y_defor.value_counts(); r = len(s)
    for t in range(2001, 2017):
        y = int(dy.get(t, 0)); rows.append((int(m), int(am), int(ap), int(pa_), t, y, r)); r -= y
C = pd.DataFrame(rows, columns=['cod_ibge', 'amaz2004', 'apto', 'pa', 'ano', 'y', 'risco'])
C = C[C.risco > 0]
C = C.merge(b[['cod_ibge', 'div2004', 'div2019', 'estavel']], on='cod_ibge', how='left')
for c in ['div2004', 'div2019', 'estavel']: C[c] = C[c].fillna(0).astype('int8')
C['divisa_mb'] = C.cod_ibge.isin(set(D.cod_ibge)).astype('int8')
C = C.merge(m05[['pec_mun']], left_on='cod_ibge', right_index=True, how='left')
C['uf_cod'] = (C.cod_ibge // 100000).astype(int)
lab_C = {'cod_ibge': 'Código IBGE do município', 'amaz2004': 'Ponto no bioma Amazônia (mapa 2004)',
         'apto': 'Apta à soja (Soares-Filho 2014): 1 apta, 0 inapta, -1 sem informação',
         'pa': 'Área protegida ou terra indígena', 'ano': 'Ano', 'y': 'Pontos desmatados no ano (MapBiomas col. 2)',
         'risco': 'Pontos com vegetação nativa no início do ano', 'div2004': 'Divisa pelo mapa 2004', 'div2019': 'Divisa pelo mapa 2019',
         'estavel': 'Divisa nos dois mapas e |s2004-s2019|<0,05', 'divisa_mb': 'Município do painel da divisa do MapBiomas (mapa 2019)',
         'pec_mun': 'Pecuarista: pastagem > 50% da agropecuária em 2003-2005 (município)', 'uf_cod': 'Código da UF'}
C.to_stata(O / 'mor_pontos_celulas.dta', write_index=False, version=118, variable_labels=lab_C)
for f in sorted(O.glob('*.dta')): print(f.name, round(f.stat().st_size / 1e6, 1), 'MB')
print(len(M), len(D), len(C))

# (4) arquivos do mapa (Figura 1): shapefiles simplificados para spshape2dta/grmap no Stata
import geopandas as gpd
G = Path('dados/brutos/geo'); MP = Path('replicacao_stata/mapa'); MP.mkdir(exist_ok=True)
mun = pd.concat([gpd.read_file(f) for f in sorted(G.glob('*municipality_2010.gpkg'))], ignore_index=True)
mun['cod_ibge'] = mun.code_muni.astype(int)
mun = mun.merge(b, on='cod_ibge', how='left')
mun['divisa'] = ((mun.div2004 == 1) | (mun.div2019 == 1)).astype(int)
mun['dif_pp'] = np.where(mun.divisa == 1, (mun.s2019 - mun.s2004) * 100, np.nan)
mun['geometry'] = mun.geometry.simplify(0.003, preserve_topology=True)
mun[['cod_ibge', 'divisa', 'dif_pp', 'geometry']].to_file(MP / 'municipios.shp')
for ano in [2004, 2019]:
    bi = gpd.read_file(G / f'biomes_{ano}.gpkg')
    am = bi[bi.name_biome == 'Amazônia'].geometry.union_all(); ce = bi[bi.name_biome == 'Cerrado'].geometry.union_all()
    ln = gpd.GeoDataFrame({'mapa': [ano]}, geometry=[am.boundary.intersection(ce.buffer(0.02)).simplify(0.003)], crs=bi.crs)
    ln.explode(index_parts=False).reset_index(drop=True).assign(id=lambda x: x.index + 1).to_file(MP / f'divisa_{ano}.shp')
# linhas da divisa no formato de coordenadas do spmap/grmap (_ID, _X, _Y; primeira linha de cada _ID em branco)
rows = []; i = 0
for ano in [2004, 2019]:
    for g in gpd.read_file(MP / f'divisa_{ano}.shp').geometry:
        i += 1; rows.append((i, np.nan, np.nan, ano))
        rows += [(i, x, y, ano) for x, y in g.coords]
pd.DataFrame(rows, columns=['_ID', '_X', '_Y', 'mapa']).to_stata(MP / 'linhas.dta', write_index=False, version=118)
for ano in [2004, 2019]:
    for ext in ['shp', 'shx', 'dbf', 'prj', 'cpg']:
        (MP / f'divisa_{ano}.{ext}').unlink(missing_ok=True)
print('mapa ok', sorted(f.name for f in MP.iterdir()))
