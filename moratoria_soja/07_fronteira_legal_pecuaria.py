"""Fronteira legal da política (bioma Amazônia pelo mapa do IBGE de 2004, usado pela Moratória da Soja) e pecuária.
(A) Divisa: parte legalmente amazônica x pós-2006, com os pontos de Heilmayr et al. (2020), cujo bioma segue o mapa de 2004;
    heterogeneidade por atividade predominante do município (MapBiomas col. 11, 2003-2005).
(B) Município: participação legalmente amazônica (mapa 2004) x pós-2006 x pecuarista, desmatamento total do MapBiomas col. 11.
(C) Uso da terra no município (pastagem, soja) no desenho (B).
Uso (dentro de moratoria_soja/): python 07_fronteira_legal_pecuaria.py  -> resultados/resultados_legal_pecuaria.json"""
import json, numpy as np, pandas as pd, pyfixest as pf
P = 'dados/processados/'
b = pd.read_csv(P + 'municipios_biomas_2004_2019.csv')
b['a2004'] = b.amz_2004 / (b.amz_2004 + b.cer_2004).clip(lower=1e-9)
b['div2004'] = (b.amz_2004 >= .05) & (b.cer_2004 >= .05)
A = pd.read_csv(P + 'painel_municipio_ano.csv')
m05 = A[A.ano.between(2003, 2005)].groupby('cod_ibge').agg(pa=('mb_pastagem_ha', 'sum'), ag=('mb_agropecuaria_ha', 'sum'), sj=('mb_soja_ha', 'sum'))
m05['pec'] = (m05.pa / m05.ag > .5).astype(int); m05['pas_sh'] = m05.pa / m05.ag; m05['soj_sh'] = m05.sj / m05.ag
div = set(b[b.div2004].code_muni)
md = m05[m05.index.isin(div)]
out = {'n_div': len(div), 'n_pec': int(md.pec.sum()), 'n_agr': int((md.pec == 0).sum()),
       'pas_sh_pec': float(md[md.pec == 1].pas_sh.mean()), 'pas_sh_agr': float(md[md.pec == 0].pas_sh.mean()),
       'soj_sh_pec': float(md[md.pec == 1].soj_sh.mean()), 'soj_sh_agr': float(md[md.pec == 0].soj_sh.mean())}
sd = md.pas_sh.std(); mu = md.pas_sh.mean()

def res(nome, m, ks, data, unid):
    t = m.tidy(); out[nome] = {k: dict(coef=float(t.loc[k, 'Estimate']), ep=float(t.loc[k, 'Std. Error']), p=float(t.loc[k, 'Pr(>|t|)'])) for k in ks}
    out[nome]['n'] = int(m._N); out[nome]['n_mun'] = int(data[unid].nunique())
    print(nome, {k: (round(v['coef'], 3), round(v['ep'], 3), round(v['p'], 3)) for k, v in out[nome].items() if isinstance(v, dict)}, out[nome]['n_mun'])

# (A) pontos
p = pd.read_csv(P + 'pontos_aptidao.csv.gz').dropna(subset=['municcode']); p = p[p.municcode.isin(div)]
out['n_pontos'] = int(len(p))
rows = []
for (m, am), s in p.groupby(['municcode', 'biome']):
    dy = s.mb2_y_defor.value_counts(); r = len(s)
    for t in range(2001, 2017):
        y = int(dy.get(t, 0)); rows.append((m, am, t, y, r)); r -= y
c = pd.DataFrame(rows, columns=['mun', 'amaz', 'ano', 'y', 'risco']); c = c[c.risco > 0].copy(); c['lrisco'] = np.log(c.risco)
c = c.merge(m05[['pec', 'pas_sh']], left_on='mun', right_index=True)
c['trat'] = c.amaz * (c.ano >= 2006); c['cel'] = c.mun.astype(str) + '_' + c.amaz.astype(str); c['ma'] = c.mun.astype(str) + '_' + c.ano.astype(str)
c['tri_pec'] = c.trat * c.pec; c['zp'] = (c.pas_sh - mu) / sd; c['tri_zp'] = c.trat * c.zp
fp = lambda f, s: pf.fepois(f, data=s, offset='lrisco', vcov={'CRV1': 'mun'})
for lab, s in [('todos', c), ('pec', c[c.pec == 1]), ('agr', c[c.pec == 0])]:
    res(f'A_{lab}', fp('y ~ trat | cel + ma', s), ['trat'], s, 'mun')
    s2 = s[s.ano > 2001]; res(f'A_{lab}_sem2001', fp('y ~ trat | cel + ma', s2), ['trat'], s2, 'mun')
res('A_int_pec', fp('y ~ trat + tri_pec | cel + ma', c), ['trat', 'tri_pec'], c, 'mun')
res('A_int_pas', fp('y ~ trat + tri_zp | cel + ma', c), ['trat', 'tri_zp'], c, 'mun')
anos_p = [t for t in range(2001, 2017) if t != 2005]
for t in anos_p: c[f'e{t}'] = c.amaz * (c.ano == t)
for lab, s in [('todos', c), ('pec', c[c.pec == 1]), ('agr', c[c.pec == 0])]:
    tt = fp('y ~ ' + '+'.join(f'e{t}' for t in anos_p) + ' | cel + ma', s).tidy()
    out[f'evento_A_{lab}'] = [dict(ano=t, coef=float(tt.loc[f'e{t}', 'Estimate']) if t != 2005 else 0., ep=float(tt.loc[f'e{t}', 'Std. Error']) if t != 2005 else 0.) for t in range(2001, 2017)]

# (B) município
M = A[['cod_ibge', 'ano', 'uf', 'desmat_prim_ha', 'mb_pastagem_ha', 'mb_soja_ha']].merge(b[['code_muni', 'a2004']], left_on='cod_ibge', right_on='code_muni')
M = M[M.cod_ibge.isin(div) & M.ano.between(1995, 2020)].merge(m05[['pec', 'pas_sh']], left_on='cod_ibge', right_index=True)
M['pos'] = (M.ano >= 2006).astype(int); M['s'] = M.a2004 * M.pos; M['s_pec'] = M.s * M.pec; M['pec_pos'] = M.pec * M.pos
M['zp'] = (M.pas_sh - mu) / sd; M['s_zp'] = M.s * M.zp; M['zp_pos'] = M.zp * M.pos
M['uf_ano'] = M.uf + '_' + M.ano.astype(str); M['pec_ano'] = M.pec.astype(str) + '_' + M.ano.astype(str)
fm = lambda f, s=M, y='desmat_prim_ha': pf.fepois(f.replace('Y', y), data=s, vcov={'CRV1': 'cod_ibge'})
res('B_s', fm('Y ~ s | cod_ibge + uf_ano'), ['s'], M, 'cod_ibge')
res('B_pec', fm('Y ~ s | cod_ibge + uf_ano', M[M.pec == 1]), ['s'], M[M.pec == 1], 'cod_ibge')
res('B_agr', fm('Y ~ s | cod_ibge + uf_ano', M[M.pec == 0]), ['s'], M[M.pec == 0], 'cod_ibge')
res('B_int_pec', fm('Y ~ s + s_pec | cod_ibge + uf_ano + pec_ano'), ['s', 's_pec'], M, 'cod_ibge')
res('B_int_pas', fm('Y ~ s + s_zp + zp_pos | cod_ibge + uf_ano'), ['s', 's_zp', 'zp_pos'], M, 'cod_ibge')
M2 = M[M.ano > 2000]; res('B_int_pec_2001', fm('Y ~ s + s_pec | cod_ibge + uf_ano + pec_ano', M2), ['s', 's_pec'], M2, 'cod_ibge')
M3 = M[M.ano.between(1998, 2020)]; res('B_int_pec_1998', fm('Y ~ s + s_pec | cod_ibge + uf_ano + pec_ano', M3), ['s', 's_pec'], M3, 'cod_ibge')
# (C) uso da terra
for y in ['mb_pastagem_ha', 'mb_soja_ha']:
    res(f'C_{y}', fm('Y ~ s + s_pec | cod_ibge + uf_ano + pec_ano', y=y), ['s', 's_pec'], M, 'cod_ibge')
# evento (B) por grupo
anos_m = [t for t in range(1998, 2021) if t != 2005]
Me = M[M.ano.between(1998, 2020)].copy()
for t in anos_m: Me[f'e{t}'] = Me.a2004 * (Me.ano == t); Me[f'p{t}'] = Me[f'e{t}'] * Me.pec
m = pf.fepois('desmat_prim_ha ~ ' + '+'.join([f'e{t}' for t in anos_m] + [f'p{t}' for t in anos_m]) + ' | cod_ibge + uf_ano + pec_ano', data=Me, vcov={'CRV1': 'cod_ibge'})
tt = m.tidy()
out['evento_B_dif_pec'] = [dict(ano=t, coef=float(tt.loc[f'p{t}', 'Estimate']) if t != 2005 else 0., ep=float(tt.loc[f'p{t}', 'Std. Error']) if t != 2005 else 0.) for t in range(1998, 2021)]
names = list(tt.index); pre = [f'p{t}' for t in anos_m if t < 2005]; R = np.zeros((len(pre), len(names)))
for i, k in enumerate(pre): R[i, names.index(k)] = 1
w = m.wald_test(R=R); out['evento_B_pre_p'] = float(w['pvalue'] if isinstance(w, (dict, pd.Series)) else w.pvalue)
print('pré-tendência evento B p =', out['evento_B_pre_p'])
json.dump(out, open('resultados/resultados_legal_pecuaria.json', 'w'), indent=1)

# (A2) pós a partir de 2009 e taxas brutas por grupo
c['trat09'] = c.amaz * (c.ano >= 2009); c['tri09'] = c.trat09 * c.pec
for lab, s in [('todos', c), ('pec', c[c.pec == 1]), ('agr', c[c.pec == 0])]:
    res(f'A09_{lab}', fp('y ~ trat09 | cel + ma', s), ['trat09'], s, 'mun')
res('A09_int_pec', fp('y ~ trat09 + tri09 | cel + ma', c), ['trat09', 'tri09'], c, 'mun')
c['per'] = np.where(c.ano <= 2005, 'pre', 'pos')
tx = c.groupby(['pec', 'amaz', 'per']).apply(lambda s: s.y.sum() / s.risco.sum() * 100)
out['taxas'] = {f'pec{a}_amaz{b}_{p}': float(v) for (a, b, p), v in tx.items()}
# (D) aptidão à soja: tripla diferença na divisa de 2004
p['apto'] = (p.suit >= 1).astype(int); p = p.dropna(subset=['suit'])
rows = []
for (m, am, ap), s in p.groupby(['municcode', 'biome', 'apto']):
    dy = s.mb2_y_defor.value_counts(); r = len(s)
    for t in range(2001, 2017):
        y = int(dy.get(t, 0)); rows.append((m, am, ap, t, y, r)); r -= y
q = pd.DataFrame(rows, columns=['mun', 'amaz', 'apto', 'ano', 'y', 'risco']); q = q[q.risco > 0].copy(); q['lrisco'] = np.log(q.risco)
q['pos'] = (q.ano >= 2006).astype(int); q['tri'] = q.amaz * q.apto * q.pos; q['amaz_pos'] = q.amaz * q.pos
q['cel'] = q.mun.astype(str) + '_' + q.amaz.astype(str) + '_' + q.apto.astype(str)
q['mb_ano'] = q.mun.astype(str) + '_' + q.amaz.astype(str) + '_' + q.ano.astype(str)
q['ma_ano'] = q.mun.astype(str) + '_' + q.apto.astype(str) + '_' + q.ano.astype(str)
res('D_inapta', fp('y ~ amaz_pos | cel + ma_ano', q[q.apto == 0]), ['amaz_pos'], q[q.apto == 0], 'mun')
res('D_apta', fp('y ~ amaz_pos | cel + ma_ano', q[q.apto == 1]), ['amaz_pos'], q[q.apto == 1], 'mun')
res('D_tripla', fp('y ~ tri | cel + mb_ano + ma_ano', q), ['tri'], q, 'mun')
json.dump(out, open('resultados/resultados_legal_pecuaria.json', 'w'), indent=1)
