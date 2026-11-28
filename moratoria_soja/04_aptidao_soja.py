"""Separa o efeito da Moratória da Soja das demais políticas definidas pelo bioma usando a aptidão do solo à soja.
Dados: amostra de pontos de Heilmayr et al. (2020), com vegetação nativa em 2000, ano de desmatamento (MapBiomas, 2001-2016),
bioma, município e aptidão agrícola (Soares-Filho et al., 2014: 0 inapto, 1 apto, 2 muito apto; e FAO/IIASA GAEZ, 0-100).
Unidade: célula município x bioma x aptidão x ano. Resultado: pontos desmatados no ano; exposição: pontos ainda com vegetação.
Lógica: DETER, embargos, crédito (Res. 3.545) e acordos da carne valem para toda terra no bioma Amazônia; a moratória só pesa onde
a soja é viável. O coeficiente Amazônia x apto x pós isola a parte específica da soja.
Uso (dentro de moratoria_soja/): python 04_aptidao_soja.py"""
import json, numpy as np, pandas as pd, pyfixest as pf, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
D = Path('dados/processados'); RS = Path('resultados')
p = pd.read_csv(D / 'pontos_aptidao.csv.gz').dropna(subset=['suit', 'municcode'])
p['apto'] = (p.suit >= 1).astype(int)
p['gaez_alto'] = (p.GAEZsuit >= p.GAEZsuit.median()).astype(int)
p['uf'] = (p.municcode // 100000).astype(int)
dv = set(pd.read_csv(D / 'painel_municipio_bioma_ano.csv').cod_ibge.unique())
ANOS = range(2001, 2017)

def celulas(pts, apt):
    """Painel célula x ano com desmatados (y) e pontos em risco no início do ano (risco)."""
    g = pts.groupby(['municcode', 'uf', 'biome', apt])
    rows = []
    for (m, uf, b, a), s in g:
        dy = s.mb2_y_defor.value_counts()
        risco = len(s)
        for t in ANOS:
            y = int(dy.get(t, 0)); rows.append((m, uf, b, a, t, y, risco)); risco -= y
    c = pd.DataFrame(rows, columns=['mun', 'uf', 'amaz', 'apto', 'ano', 'y', 'risco'])
    c = c[c.risco > 0].copy(); c['lrisco'] = np.log(c.risco)
    c['pos'] = (c.ano >= 2006).astype(int); c['pos09'] = (c.ano >= 2009).astype(int)
    for k in ['mun', 'uf']: c[k] = c[k].astype(str)
    c['cel'] = c.mun + '_' + c.amaz.astype(str) + '_' + c.apto.astype(str)
    c['mb_ano'] = c.mun + '_' + c.amaz.astype(str) + '_' + c.ano.astype(str)
    c['ma_ano'] = c.mun + '_' + c.apto.astype(str) + '_' + c.ano.astype(str)
    c['mun_ano'] = c.mun + '_' + c.ano.astype(str)
    c['tri'] = c.amaz * c.apto * c.pos; c['tri09'] = c.amaz * c.apto * c.pos09
    c['amaz_pos'] = c.amaz * c.pos; c['apto_pos'] = c.apto * c.pos
    return c

def est(nome, fml, data, coef):
    m = pf.fepois(fml, data=data, offset='lrisco', vcov={'CRV1': 'mun'}); t = m.tidy().loc[coef]
    r = dict(coef=float(t.Estimate), ep=float(t['Std. Error']), p=float(t['Pr(>|t|)']), efeito=float(np.exp(t.Estimate) - 1),
             n=int(m._N), municipios=int(data.mun.nunique()))
    print(f"{nome:62s} {r['coef']:+.3f} ({r['ep']:.3f}) p={r['p']:.3f}  {r['efeito']:+.0%}  N={r['n']}  mun={r['municipios']}")
    return r

out = {}
div = celulas(p[p.municcode.isin(dv)], 'apto')
tot = celulas(p, 'apto')
print('pontos na divisa:', int(p.municcode.isin(dv).sum()), '| municípios:', div.mun.nunique())
# 1) divisa: diferença dupla por classe de aptidão (EF célula + município x aptidão x ano)
out['div_inapto'] = est('Divisa, terra INAPTA: Amazônia x pós', 'y ~ amaz_pos | cel + ma_ano', div[div.apto == 0], 'amaz_pos')
out['div_apto'] = est('Divisa, terra APTA: Amazônia x pós', 'y ~ amaz_pos | cel + ma_ano', div[div.apto == 1], 'amaz_pos')
# 2) divisa: tripla diferença (EF célula + município x bioma x ano + município x aptidão x ano)
out['div_tripla'] = est('Divisa, tripla: Amazônia x apto x pós', 'y ~ tri | cel + mb_ano + ma_ano', div, 'tri')
out['div_tripla09'] = est('Divisa, tripla com pós = 2009', 'y ~ tri09 | cel + mb_ano + ma_ano', div, 'tri09')
dg = celulas(p[p.municcode.isin(dv)], 'gaez_alto')
out['div_tripla_gaez'] = est('Divisa, tripla com GAEZ acima da mediana', 'y ~ tri | cel + mb_ano + ma_ano', dg, 'tri')
dsp = celulas(p[p.municcode.isin(dv) & (p.pa == 0)], 'apto')
out['div_tripla_sem_ap'] = est('Divisa, tripla sem áreas protegidas/TIs', 'y ~ tri | cel + mb_ano + ma_ano', dsp, 'tri')
# 3) amostra completa (Amazônia + Cerrado), como em Heilmayr et al.: EF célula, município x ano, aptidão x UF x ano
tot['apto_uf_ano'] = tot.apto.astype(str) + '_' + tot.uf + '_' + tot.ano.astype(str)
tot['amaz_uf_ano'] = tot.amaz.astype(str) + '_' + tot.uf + '_' + tot.ano.astype(str)
out['tot_tripla'] = est('Todos os municípios, tripla (EF mun x ano, apto x UF x ano)', 'y ~ tri + amaz_pos | cel + mun_ano + apto_uf_ano', tot, 'tri')
out['tot_tripla_amazuf'] = est('Todos, tripla + EF bioma x UF x ano', 'y ~ tri | cel + mun_ano + apto_uf_ano + amaz_uf_ano', tot, 'tri')

# 4) estudo de evento da tripla na divisa (base 2005)
for t in ANOS:
    if t != 2005: div[f'e{t}'] = div.amaz * div.apto * (div.ano == t)
ev = [f'e{t}' for t in ANOS if t != 2005]
m = pf.fepois('y ~ ' + '+'.join(ev) + ' | cel + mb_ano + ma_ano', data=div, offset='lrisco', vcov={'CRV1': 'mun'}); tt = m.tidy()
es = [dict(ano=int(k[1:]), coef=float(tt.loc[k, 'Estimate']), ep=float(tt.loc[k, 'Std. Error'])) for k in ev] + [dict(ano=2005, coef=0., ep=0.)]
es = sorted(es, key=lambda r: r['ano']); out['evento_tripla_divisa'] = es
pre = [k for k in ev if int(k[1:]) < 2005]; w = m.wald_test(R=np.eye(len(ev))[[ev.index(k) for k in pre]])
out['evento_pre_p'] = float(w['pvalue']) if isinstance(w, (dict, pd.Series)) else float(getattr(w, 'pvalue', np.nan))
# taxas brutas na divisa: % da vegetação de 2000 desmatada por ano, por parte e aptidão
tx = div.groupby(['amaz', 'apto', 'pos']).apply(lambda s: s.y.sum() / s.risco.sum() * 100).round(3)
out['taxas_divisa'] = {f'amaz{a}_apto{b}_pos{c}': float(v) for (a, b, c), v in tx.items()}
print(tx.unstack())
json.dump(out, open(RS / 'resultados_aptidao.json', 'w'), indent=1)

fig, ax = plt.subplots(figsize=(7, 4))
x = [r['ano'] for r in es]; y = np.array([r['coef'] for r in es]); e = np.array([r['ep'] for r in es])
ax.axhline(0, color='grey', lw=.8); ax.axvline(2005.5, color='grey', ls=':', lw=.8)
ax.errorbar(x, y, yerr=1.96 * e, fmt='o', color='#1f4e79', capsize=3)
ax.set_ylabel('Coeficiente Poisson (log), IC 95%\nbase = 2005'); ax.set_xlabel('')
ax.set_title('Divisa: parte amazônica x terra apta à soja (tripla diferença)', fontsize=10)
for s in ['top', 'right']: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(RS / 'fig_evento_aptidao.png', dpi=200)
