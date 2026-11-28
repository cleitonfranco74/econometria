"""Participação de cada município no bioma Amazônia segundo o mapa de biomas do IBGE de 2004 (o usado pela Moratória da Soja)
e o de 2019 (o usado pelo MapBiomas col. 11). Polígonos: pacote geobr (Ipea), www.ipea.gov.br/geobr/data_gpkg/
(biomes/2004, biomes/2019, municipality/2010 por UF). Saída: dados/processados/municipios_biomas_2004_2019.csv.
Uso (dentro de moratoria_soja/): python 05a_biomas_2004.py"""
import geopandas as gpd, pandas as pd
from pathlib import Path
G = Path('dados/brutos/geo')
mun = pd.concat([gpd.read_file(f) for f in sorted(G.glob('*municipality_2010.gpkg'))], ignore_index=True).to_crs(5880)
mun['area'] = mun.area
out = mun[['code_muni', 'name_muni', 'abbrev_state', 'area']].copy()
for ano in [2004, 2019]:
    b = gpd.read_file(G / f'biomes_{ano}.gpkg').to_crs(5880)
    for nome, col in [('Amazônia', 'amz'), ('Cerrado', 'cer')]:
        g = b[b.name_biome == nome].geometry.union_all()
        out[f'{col}_{ano}'] = (mun.geometry.intersection(g).area / mun.area).values
out['code_muni'] = out.code_muni.astype(int)
out.drop(columns='geometry', errors='ignore').to_csv('dados/processados/municipios_biomas_2004_2019.csv', index=False)
x = out
for ano in [2004, 2019]:
    x[f'divisa_{ano}'] = ((x[f'amz_{ano}'] >= .05) & (x[f'cer_{ano}'] >= .05)).astype(int)
print(pd.crosstab(x.divisa_2004, x.divisa_2019, margins=True))
print('mudança média |amz2004 - amz2019| entre municípios da divisa (2019):', (x.amz_2004 - x.amz_2019).abs()[x.divisa_2019 == 1].describe().round(3).to_dict())
