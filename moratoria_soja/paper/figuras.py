"""Figuras do paper. Uso (dentro de moratoria_soja/): python paper/figuras.py [pt|en]  -> paper/figs/ ou paper/figs_en/"""
import sys, json, numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
LANG = sys.argv[1] if len(sys.argv) > 1 else 'pt'; T = lambda pt, en: pt if LANG == 'pt' else en
D = Path('dados/processados'); RS = Path('resultados'); G = Path('dados/brutos/geo')
F = Path('paper/figs' if LANG == 'pt' else 'paper/figs_en'); F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family': 'serif', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
PEC, AGR = '#8c510a', '#1f4e79'
r = json.load(open(RS / 'resultados_legal_pecuaria.json'))

# pecuária por município (MapBiomas col. 11, 2003-2005) e divisa legal (mapa 2004)
A = pd.read_csv(D / 'painel_municipio_ano.csv', usecols=['cod_ibge', 'ano', 'mb_pastagem_ha', 'mb_agropecuaria_ha'])
m05 = A[A.ano.between(2003, 2005)].groupby('cod_ibge')[['mb_pastagem_ha', 'mb_agropecuaria_ha']].sum()
m05['pas'] = m05.mb_pastagem_ha / m05.mb_agropecuaria_ha * 100
b = pd.read_csv(D / 'municipios_biomas_2004_2019.csv'); b['div'] = (b.amz_2004 >= .05) & (b.cer_2004 >= .05)

# Figura 1: mapa
mun = pd.concat([gpd.read_file(f) for f in sorted(G.glob('*municipality_2010.gpkg'))], ignore_index=True)
mun['code_muni'] = mun.code_muni.astype(int); mun = mun.merge(b[['code_muni', 'div']], on='code_muni')
dv = mun[mun['div']].merge(m05[['pas']], left_on='code_muni', right_index=True)
xmin, ymin, xmax, ymax = dv.total_bounds
fig, ax = plt.subplots(figsize=(6.3, 6.3))
mun.plot(ax=ax, color='#f2f2f2', edgecolor='white', lw=.2)
dv.plot(ax=ax, column='pas', cmap='BrBG_r', vmin=0, vmax=100, edgecolor='grey', lw=.2, legend=True,
        legend_kwds={'label': T('Pastagem na área agropecuária do município, 2003–2005 (%)', 'Pasture in municipal agricultural area, 2003–2005 (%)'),
                     'shrink': .6, 'orientation': 'horizontal', 'pad': .03})
bi = gpd.read_file(G / 'biomes_2004.gpkg')
am = bi[bi.name_biome == 'Amazônia'].geometry.union_all(); ce = bi[bi.name_biome == 'Cerrado'].geometry.union_all()
gpd.GeoSeries([am.boundary.intersection(ce.buffer(0.02))], crs=bi.crs).plot(ax=ax, color='black', lw=1.2)
ax.plot([], [], color='black', lw=1.2, label=T('Limite legal do bioma Amazônia (IBGE, 2004)', 'Legal boundary of the Amazon biome (IBGE, 2004)'))
ax.legend(loc='lower left', fontsize=7, frameon=True)
ax.set_xlim(xmin - .5, xmax + .5); ax.set_ylim(ymin - .5, ymax + .5); ax.set_axis_off()
fig.tight_layout(); fig.savefig(F / 'fig1_mapa.pdf'); plt.close()

# Figura 2: taxa anual de desmatamento por parte, municípios pecuaristas e agrícolas (pontos)
p = pd.read_csv(D / 'pontos_aptidao.csv.gz').dropna(subset=['municcode'])
p = p[p.municcode.isin(set(b[b['div']].code_muni))]
p = p.merge((m05.pas > 50).astype(int).rename('pec'), left_on='municcode', right_index=True)
rows = []
for (pec, am_), s in p.groupby(['pec', 'biome']):
    dy = s.mb2_y_defor.value_counts(); rk = len(s)
    for t in range(2001, 2017):
        y = int(dy.get(t, 0)); rows.append((pec, am_, t, y / rk * 100)); rk -= y
tx = pd.DataFrame(rows, columns=['pec', 'amaz', 'ano', 'taxa'])
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
for a in axs: a.set_xticks([2002, 2006, 2010, 2014])
for ax, pec, tit in [(axs[0], 1, T('Municípios pecuaristas', 'Cattle-ranching municipalities')), (axs[1], 0, T('Municípios agrícolas', 'Cropland municipalities'))]:
    for am_, cor, ls, lab in [(1, PEC if pec else AGR, '-', T('Parte legalmente amazônica', 'Legal Amazon portion')), (0, 'grey', '--', T('Parte de cerrado', 'Cerrado portion'))]:
        s = tx[(tx.pec == pec) & (tx.amaz == am_)]; ax.plot(s.ano, s.taxa, color=cor, ls=ls, label=lab)
    ax.set_title(tit, fontsize=9); ax.axvline(2005.5, color='grey', ls=':', lw=.8); ax.legend(frameon=False, fontsize=7)
axs[0].set_ylabel(T('Desmatamento anual (% da vegetação\nnativa remanescente)', 'Annual deforestation (% of remaining\nnative vegetation)'))
fig.tight_layout(); fig.savefig(F / 'fig2_taxas.pdf'); plt.close()

# Figura 3: estudo de evento do desenho da divisa legal, por grupo
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.axhline(0, color='grey', lw=.7); ax.axvline(2005.5, color='grey', ls=':', lw=.8)
for k, cor, lab, dl in [('evento_A_pec', PEC, T('Municípios pecuaristas', 'Cattle-ranching municipalities'), -.12), ('evento_A_agr', AGR, T('Municípios agrícolas', 'Cropland municipalities'), .12)]:
    e = r[k]; ax.errorbar(np.array([x['ano'] for x in e]) + dl, [x['coef'] for x in e], yerr=1.96 * np.array([x['ep'] for x in e]),
                          fmt='o', ms=3.5, color=cor, capsize=2, lw=.9, label=lab)
ax.set_ylabel(T('Coeficiente Poisson (log), IC 95%', 'Poisson coefficient (log), 95% CI'))
ax.legend(frameon=False, fontsize=7.5, loc='lower left'); fig.tight_layout(); fig.savefig(F / 'fig3_evento.pdf'); plt.close()
print('ok')
