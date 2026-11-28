"""Figuras do paper. Uso (dentro de moratoria_soja/): python paper/figuras.py [pt|en]  -> paper/figs/ ou paper/figs_en/"""
import sys, json, numpy as np, pandas as pd, geopandas as gpd, pyfixest as pf, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
D = Path('dados/processados'); RS = Path('resultados'); LANG = sys.argv[1] if len(sys.argv) > 1 else 'pt'; T = lambda pt, en: pt if LANG == 'pt' else en
F = Path('paper/figs' if LANG == 'pt' else 'paper/figs_en'); F.mkdir(exist_ok=True); G = Path('dados/brutos/geo')
plt.rcParams.update({'font.family': 'serif', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
AZ, LA = '#1f4e79', '#c55a11'
def es_plot(ax, anos, coef, ep, cor, lab=None, desl=0.):
    x = np.array(anos) + desl
    ax.errorbar(x, coef, yerr=1.96 * np.array(ep), fmt='o', ms=3.5, color=cor, capsize=2, lw=.9, label=lab)
def base(ax):
    ax.axhline(0, color='grey', lw=.7); ax.axvline(2005.5, color='grey', ls=':', lw=.8)
    ax.set_ylabel(T('Coeficiente Poisson (log), IC 95%', 'Poisson coefficient (log), 95% CI'))

# Figura 1: mapa das duas divisas
b = pd.read_csv(D / 'municipios_biomas_2004_2019.csv')
for a in [2004, 2019]:
    b[f'a{a}'] = b[f'amz_{a}'] / (b[f'amz_{a}'] + b[f'cer_{a}']).clip(lower=1e-9)
    b[f'div{a}'] = (b[f'amz_{a}'] >= .05) & (b[f'cer_{a}'] >= .05)
mun = pd.concat([gpd.read_file(f) for f in sorted(G.glob('*municipality_2010.gpkg'))], ignore_index=True)
mun['code_muni'] = mun.code_muni.astype(int); mun = mun.merge(b, on='code_muni')
dv = mun[mun.div2004 | mun.div2019].copy(); dv['dif'] = (dv.a2019 - dv.a2004) * 100
xmin, ymin, xmax, ymax = dv.total_bounds
fig, ax = plt.subplots(figsize=(6.3, 6.3))
mun.plot(ax=ax, color='#f2f2f2', edgecolor='white', lw=.2, rasterized=True)
dv.plot(ax=ax, column='dif', cmap='RdBu', vmin=-60, vmax=60, edgecolor='grey', lw=.2, legend=True, rasterized=True,
        legend_kwds={'label': T('Participação amazônica: mapa 2019 − mapa 2004 (p.p.)', 'Amazon share: 2019 map − 2004 map (p.p.)'), 'shrink': .6, 'orientation': 'horizontal', 'pad': .03})
for ano, cor, ls in [(2004, 'black', '-'), (2019, LA, '--')]:
    bi = gpd.read_file(G / f'biomes_{ano}.gpkg')
    am = bi[bi.name_biome == 'Amazônia'].geometry.union_all(); ce = bi[bi.name_biome == 'Cerrado'].geometry.union_all()
    gpd.GeoSeries([am.boundary.intersection(ce.buffer(0.02))], crs=bi.crs).plot(ax=ax, color=cor, lw=1.1, ls=ls, rasterized=True)  # só a divisa Amazônia-Cerrado
ax.plot([], [], color='black', lw=1.1, label=T('Limite do bioma Amazônia, IBGE 2004 (fronteira legal)', 'Amazon biome boundary, IBGE 2004 (legal boundary)'))
ax.plot([], [], color=LA, lw=1.1, ls='--', label=T('Limite do bioma Amazônia, IBGE 2019 (fronteira ecológica)', 'Amazon biome boundary, IBGE 2019 (ecological boundary)'))
ax.legend(loc='lower left', fontsize=7, frameon=True)
ax.set_xlim(xmin - .5, xmax + .5); ax.set_ylim(ymin - .5, ymax + .5); ax.set_axis_off()
fig.tight_layout(); fig.savefig(F / 'fig1_mapa_divisas.pdf', dpi=300); plt.close()

# Figura 2: trajetórias do desmatamento nas partes dos municípios da divisa (mapa 2019) e soja
d = pd.read_csv(D / 'painel_municipio_bioma_ano.csv')
g = d.groupby(['ano', 'bioma'])[['desmat_prim_ha', 'soja_ha', 'pastagem_ha']].sum().reset_index()
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9))
for bio, cor in [('Amazônia', AZ), ('Cerrado', LA)]:
    s = g[g.bioma == bio]
    axs[0].plot(s.ano, s.desmat_prim_ha / 1e3, color=cor, label=T(f'Parte {"amazônica" if bio == "Amazônia" else "de cerrado"}', f'{"Amazon" if bio == "Amazônia" else "Cerrado"} portion'))
    axs[1].plot(s.ano, s.soja_ha / 1e3, color=cor)
for a, t in zip(axs, [T('Desmatamento primário (mil ha)', 'Primary deforestation (1,000 ha)'), T('Área de soja (mil ha)', 'Soy area (1,000 ha)')]):
    a.set_title(t, fontsize=9); a.axvline(2006, color='grey', ls=':', lw=.8)
axs[0].legend(frameon=False, fontsize=7.5)
fig.tight_layout(); fig.savefig(F / 'fig2_trajetorias.pdf'); plt.close()

# Figura 3: estudo de evento do desenho da divisa com o mapa de 2019 (MapBiomas 11) e com o mapa de 2004 (pontos)
r = json.load(open(RS / 'resultados_preliminares.json'))['event']['Divisa: parte amazônica vs. parte de cerrado']
anos = sorted(int(k) for k in r) + [2005]; anos.sort()
c19 = [r[str(t)][0] if str(t) in r else 0 for t in anos]; e19 = [r[str(t)][1] if str(t) in r else 0 for t in anos]
p = pd.read_csv(D / 'pontos_aptidao.csv.gz').dropna(subset=['municcode'])
p = p[p.municcode.isin(set(b[b.div2004].code_muni))]
rows = []
for (m, am), s in p.groupby(['municcode', 'biome']):
    dy = s.mb2_y_defor.value_counts(); rk = len(s)
    for t in range(2001, 2017):
        y = int(dy.get(t, 0)); rows.append((m, am, t, y, rk)); rk -= y
c = pd.DataFrame(rows, columns=['mun', 'amaz', 'ano', 'y', 'risco']); c = c[c.risco > 0].copy(); c['lrisco'] = np.log(c.risco)
c['cel'] = c.mun.astype(str) + '_' + c.amaz.astype(str); c['mun_ano'] = c.mun.astype(str) + '_' + c.ano.astype(str)
ev = [t for t in range(2001, 2017) if t != 2005]
for t in ev: c[f'e{t}'] = c.amaz * (c.ano == t)
m = pf.fepois('y ~ ' + '+'.join(f'e{t}' for t in ev) + ' | cel + mun_ano', data=c, offset='lrisco', vcov={'CRV1': 'mun'}); tt = m.tidy()
a04 = sorted(ev + [2005]); c04 = [tt.loc[f'e{t}', 'Estimate'] if t != 2005 else 0 for t in a04]; e04 = [tt.loc[f'e{t}', 'Std. Error'] if t != 2005 else 0 for t in a04]
fig, ax = plt.subplots(figsize=(7, 3.2)); base(ax)
es_plot(ax, anos, c19, e19, AZ, T('Partes pelo mapa de 2019 (MapBiomas col. 11, hectares)', 'Portions by the 2019 map (MapBiomas col. 11, hectares)'), -.15)
es_plot(ax, a04, c04, e04, LA, T('Partes pelo mapa de 2004 (pontos, taxa)', 'Portions by the 2004 map (points, rate)'), .15)
ax.legend(frameon=False, fontsize=7.5, loc='lower left'); fig.tight_layout(); fig.savefig(F / 'fig3_evento_divisa.pdf'); plt.close()
if LANG == 'pt': json.dump({'evento_pontos_2004': [dict(ano=t, coef=float(a), ep=float(e)) for t, a, e in zip(a04, c04, e04)]},
          open(RS / 'resultados_evento_2004.json', 'w'), indent=1)

# Figura 4: estudo de evento do desenho (B): participações de 2004 e 2019 juntas
A = pd.read_csv(D / 'painel_municipio_ano.csv', usecols=['cod_ibge', 'ano', 'uf', 'desmat_prim_ha'])
A = A.merge(b[['code_muni', 'a2004', 'a2019', 'div2004', 'div2019']], left_on='cod_ibge', right_on='code_muni')
A = A[(A.div2004 | A.div2019) & A.ano.between(1998, 2020)].copy(); A['uf_ano'] = A.uf + '_' + A.ano.astype(str)
evb = [t for t in range(1998, 2021) if t != 2005]
for t in evb: A[f'L{t}'] = A.a2004 * (A.ano == t); A[f'E{t}'] = A.a2019 * (A.ano == t)
m = pf.fepois('desmat_prim_ha ~ ' + '+'.join([f'L{t}' for t in evb] + [f'E{t}' for t in evb]) + ' | cod_ibge + uf_ano', data=A, vcov={'CRV1': 'cod_ibge'})
tt = m.tidy(); ab = sorted(evb + [2005])
fig, ax = plt.subplots(figsize=(7, 3.2)); base(ax)
for pre, cor, lab, dl in [('L', 'black', T('Participação pelo mapa de 2004 (fronteira legal)', 'Share by the 2004 map (legal boundary)'), -.15), ('E', LA, T('Participação pelo mapa de 2019 (fronteira ecológica)', 'Share by the 2019 map (ecological boundary)'), .15)]:
    es_plot(ax, ab, [tt.loc[f'{pre}{t}', 'Estimate'] if t != 2005 else 0 for t in ab], [tt.loc[f'{pre}{t}', 'Std. Error'] if t != 2005 else 0 for t in ab], cor, lab, dl)
ax.legend(frameon=False, fontsize=7.5, loc='lower left'); fig.tight_layout(); fig.savefig(F / 'fig4_evento_legal_ecologica.pdf'); plt.close()

# Figura 5: estudo de evento da tripla diferença por aptidão
r = json.load(open(RS / 'resultados_aptidao.json'))['evento_tripla_divisa']
fig, ax = plt.subplots(figsize=(7, 3)); base(ax)
es_plot(ax, [x['ano'] for x in r], [x['coef'] for x in r], [x['ep'] for x in r], AZ)
fig.tight_layout(); fig.savefig(F / 'fig5_evento_aptidao.pdf'); plt.close()
print('ok')
