"""Cronologia da queda na divisa: só a moratória (2006-2008) x moratória + restrição de crédito rural (Res. CMN 3.545,
obrigatória a partir de julho de 2008) e acordos da carne (2009 em diante).
Lê as bases do pacote de replicação (replicacao_stata/dados/). Uso (dentro de moratoria_soja/): python 08_cronologia_credito.py
Saída: resultados/resultados_cronologia.json"""
import json, numpy as np, pandas as pd, pyfixest as pf
D = 'replicacao_stata/dados/'; cv = {'CRV1': 'cod_ibge'}; out = {}
V = pd.read_stata(D + 'mor_divisa_2019.dta'); V = V[V.ano.between(1998, 2020)].copy()
V['p1'] = V.parte_amazonia * V.ano.between(2006, 2008); V['p2'] = V.parte_amazonia * (V.ano >= 2009)
V['parte'] = V.cod_ibge.astype(str) + V.bioma; V['ma'] = V.cod_ibge.astype(str) + '_' + V.ano.astype(str)
C = pd.read_stata(D + 'mor_pontos_celulas.dta')
P = C[C.div2004 == 1].groupby(['cod_ibge', 'amaz2004', 'ano'], as_index=False).agg(y=('y', 'sum'), risco=('risco', 'sum'), pec_mun=('pec_mun', 'max'))
P['p1'] = P.amaz2004 * P.ano.between(2006, 2008); P['p2'] = P.amaz2004 * (P.ano >= 2009)
P['parte'] = P.cod_ibge.astype(str) + '_' + P.amaz2004.astype(str); P['ma'] = P.cod_ibge.astype(str) + '_' + P.ano.astype(str); P['lr'] = np.log(P.risco)
def est(nome, m, data):
    t = m.tidy(); w = m.wald_test(R=np.array([[1, -1]])); pv = float(w['pvalue'] if isinstance(w, (dict, pd.Series)) else w.pvalue)
    out[nome] = {k: dict(coef=float(t.loc[k, 'Estimate']), ep=float(t.loc[k, 'Std. Error']), p=float(t.loc[k, 'Pr(>|t|)'])) for k in ['p1', 'p2']}
    out[nome].update(p_igual=pv, n_mun=int(data.cod_ibge.nunique()), n=int(m._N)); print(nome, {k: round(v['coef'], 3) for k, v in out[nome].items() if isinstance(v, dict)}, round(pv, 3))
for g, s in [('todos', V), ('pec', V[V.pec_part == 1]), ('agr', V[V.pec_part == 0])]:
    est(f'mb2019_{g}', pf.fepois('desmat_prim_ha ~ p1 + p2 | parte + ma', s, vcov=cv), s)
for g, s in [('todos', P), ('pec', P[P.pec_mun == 1]), ('agr', P[P.pec_mun == 0])]:
    est(f'pontos2004_{g}', pf.fepois('y ~ p1 + p2 | parte + ma', s, offset='lr', vcov=cv), s)
json.dump(out, open('resultados/resultados_cronologia.json', 'w'), indent=1)
