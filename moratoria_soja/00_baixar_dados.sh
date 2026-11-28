#!/usr/bin/env bash
# Baixa os insumos públicos para dados/brutos/. Rodar de dentro de moratoria_soja/.
set -e; D=dados/brutos; mkdir -p $D
# IBGE: lista de municípios
curl -s https://servicodados.ibge.gov.br/api/v1/localidades/municipios -o $D/ibge_municipios.json
# IBGE/PAM (SIDRA 5457): soja (c782 = 40124) - área plantada (8331), área colhida (216), quantidade produzida (214), 1995-2024
for y in $(seq 1995 2024); do
  curl -s "https://apisidra.ibge.gov.br/values/t/5457/n6/all/v/8331,216,214/p/$y/c782/40124" -o $D/pam_soja_$y.json
done
# IBGE: área territorial dos municípios (Censo 2022, SIDRA 4714)
curl -s "https://apisidra.ibge.gov.br/values/t/4714/n6/all/v/6318/p/2022" -o $D/area_municipios.json
# MapBiomas Coleção 11: desmatamento anual por município e bioma (1987-2025)
curl -sL "https://brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/10/MAPBIOMAS-BRAZIL-DEFORESTATION-ANNUAL-MUNICIPALITY-COLLECTION_11.xlsx" -o $D/mapbiomas_desmatamento_municipio.xlsx
echo "ok"

# Mapas de biomas do IBGE (2004 e 2019) e malha municipal 2010, via espelho do pacote geobr no Ipea (para 05a_biomas_2004.py)
mkdir -p $D/geo
for f in biomes/2004/biomes_2004.gpkg biomes/2019/biomes_2019.gpkg; do curl -sL -o $D/geo/$(basename $f) https://www.ipea.gov.br/geobr/data_gpkg/$f; done
for uf in 11 12 13 14 15 16 17 21 22 51 52; do curl -sL -o $D/geo/${uf}municipality_2010.gpkg https://www.ipea.gov.br/geobr/data_gpkg/municipality/2010/${uf}municipality_2010.gpkg; done
# Amostra de pontos de Heilmayr et al. (2020), Harvard Dataverse doi:10.7910/DVN/LE42B1 (1,1 GB, lida em fluxo)
curl -sL https://dataverse.harvard.edu/api/access/datafile/6699396 | python 04a_heilmayr_pontos.py
