"""Tripla diferença na divisa Amazônia-Cerrado (delimitação de biomas de 2019, MapBiomas col. 11):
parte amazônica x pós-2006 x exposição do município à soja antes da moratória.
Se a moratória explica a queda do desmatamento na parte amazônica, a queda deve ser maior onde a soja pesava.
Uso (dentro de moratoria_soja/): python 06_tripla_soja_2019.py  -> resultados/resultados_tripla_2019.json"""
import json, numpy as np, pandas as pd, pyfixest as pf
D = 'dados/processados/painel_municipio_bioma_ano.csv'
d = pd.read_csv(D); d = d[d.ano.between(1998, 2020)].copy()
d['trat'] = d.parte_amazonia * d.pos_2006
d['mb'] = d.cod_ibge.astype(str) + d.bioma; d['ma'] = d.cod_ibge.astype(str) + '_' + d.ano.astype(str)
m05 = d[d.ano.between(2001, 2005)].groupby('cod_ibge').agg(sj=('soja_ha', 'sum'), ag=('agropecuaria_ha', 'sum'), pa=('pastagem_ha', 'sum'))
m05['soja_share'] = m05.sj / m05.ag; m05['pec'] = (m05.pa / m05.ag > .5).astype(int)
d = d.merge(m05[['soja_share', 'pec']].reset_index(), on='cod_ibge')
mu = d.drop_duplicates('cod_ibge')
d['z'] = (d.soja_share - mu.soja_share.mean()) / mu.soja_share.std()
d['tri_soj'] = d.trat * d.sojicultor_pre; d['tri_z'] = d.trat * d.z; d['tri_pec'] = d.trat * d.pec
out = {'n_mun': int(mu.shape[0]), 'n_sojicultor': int(mu.sojicultor_pre.sum()), 'n_pec': int(mu.pec.sum()),
       'soja_share_media': float(mu.soja_share.mean()), 'soja_share_dp': float(mu.soja_share.std()),
       'soja_share_sojic': float(mu[mu.sojicultor_pre == 1].soja_share.mean()), 'soja_share_nao': float(mu[mu.sojicultor_pre == 0].soja_share.mean()),
       'corr_soja_pec': float(np.corrcoef(mu.soja_share, mu.pec)[0, 1])}
def run(nome, f, coefs, data=d):
    m = pf.fepois(f, data=data, vcov={'CRV1': 'cod_ibge'}); t = m.tidy()
    out[nome] = {c: dict(coef=float(t.loc[c, 'Estimate']), ep=float(t.loc[c, 'Std. Error']), p=float(t.loc[c, 'Pr(>|t|)'])) for c in coefs}
    out[nome]['n'] = int(m._N); out[nome]['n_mun'] = int(data.cod_ibge.nunique())
    print(nome, {c: (round(v['coef'], 3), round(v['ep'], 3), round(v['p'], 3)) for c, v in out[nome].items() if isinstance(v, dict)})
f0 = 'desmat_prim_ha ~ {} | mb + ma'
run('(1) divisa', f0.format('trat'), ['trat'])
run('(2) x sojicultor', f0.format('trat + tri_soj'), ['trat', 'tri_soj'])
run('(3) x participação da soja', f0.format('trat + tri_z'), ['trat', 'tri_z'])
run('(4) x pecuarista', f0.format('trat + tri_pec'), ['trat', 'tri_pec'])
run('(5) soja e pecuária juntas', f0.format('trat + tri_z + tri_pec'), ['trat', 'tri_z', 'tri_pec'])
d09 = d.copy(); d09['trat'] = d09.parte_amazonia * (d09.ano >= 2009); d09['tri_z'] = d09.trat * d09.z
run('(6) pós a partir de 2009, x participação da soja', f0.format('trat + tri_z'), ['trat', 'tri_z'], d09)
run('(7) só municípios sojicultores, x participação da soja', f0.format('trat + tri_z'), ['trat', 'tri_z'], d[d.sojicultor_pre == 1])
dt = d.copy(); dt['desmat_ha'] = dt.desmat_ha
run('(8) desmatamento total (primário + secundário), x participação da soja', 'desmat_ha ~ trat + tri_z | mb + ma', ['trat', 'tri_z'], dt)
# estudos de evento (base 2005)
anos = [t for t in range(1998, 2021) if t != 2005]
for t in anos: d[f'e{t}'] = d.parte_amazonia * (d.ano == t); d[f'z{t}'] = d[f'e{t}'] * d.z
tt = pf.fepois('desmat_prim_ha ~ ' + '+'.join(f'e{t}' for t in anos) + ' | mb + ma', data=d, vcov={'CRV1': 'cod_ibge'}).tidy()
out['evento_divisa'] = [dict(ano=t, coef=float(tt.loc[f'e{t}', 'Estimate']) if t != 2005 else 0., ep=float(tt.loc[f'e{t}', 'Std. Error']) if t != 2005 else 0.) for t in range(1998, 2021)]
m = pf.fepois('desmat_prim_ha ~ ' + '+'.join([f'e{t}' for t in anos] + [f'z{t}' for t in anos]) + ' | mb + ma', data=d, vcov={'CRV1': 'cod_ibge'}); tt = m.tidy()
out['evento_tripla'] = [dict(ano=t, coef=float(tt.loc[f'z{t}', 'Estimate']) if t != 2005 else 0., ep=float(tt.loc[f'z{t}', 'Std. Error']) if t != 2005 else 0.) for t in range(1998, 2021)]
pre = [f'z{t}' for t in anos if t < 2005]; names = list(tt.index)
R = np.zeros((len(pre), len(names)));
for i, k in enumerate(pre): R[i, names.index(k)] = 1
w = m.wald_test(R=R); out['evento_tripla_pre_p'] = float(w['pvalue'] if isinstance(w, (dict, pd.Series)) else w.pvalue)
print('pré-tendência tripla p =', out['evento_tripla_pre_p'])
# trajetórias por grupo
g = d.groupby(['sojicultor_pre', 'bioma', 'ano']).desmat_prim_ha.sum().reset_index()
out['trajetorias'] = g.to_dict(orient='records')
json.dump(out, open('resultados/resultados_tripla_2019.json', 'w'), indent=1)

# robustez à tendência: tendência linear específica (parte amazônica x exposição x ano) e pré-teste do evento com o indicador binário
d['tend_z'] = d.parte_amazonia * d.z * (d.ano - 2005); d['tend_soj'] = d.parte_amazonia * d.sojicultor_pre * (d.ano - 2005)
d['tend_amz'] = d.parte_amazonia * (d.ano - 2005)
run('(9) x participação da soja, com tendência linear específica', f0.format('trat + tri_z + tend_z + tend_amz'), ['trat', 'tri_z', 'tend_z'])
run('(10) x sojicultor, com tendência linear específica', f0.format('trat + tri_soj + tend_soj + tend_amz'), ['trat', 'tri_soj', 'tend_soj'])
for t in anos: d[f's{t}'] = d[f'e{t}'] * d.sojicultor_pre
m = pf.fepois('desmat_prim_ha ~ ' + '+'.join([f'e{t}' for t in anos] + [f's{t}' for t in anos]) + ' | mb + ma', data=d, vcov={'CRV1': 'cod_ibge'}); tt = m.tidy()
out['evento_tripla_sojicultor'] = [dict(ano=t, coef=float(tt.loc[f's{t}', 'Estimate']) if t != 2005 else 0., ep=float(tt.loc[f's{t}', 'Std. Error']) if t != 2005 else 0.) for t in range(1998, 2021)]
names = list(tt.index); pre = [f's{t}' for t in anos if t < 2005]; R = np.zeros((len(pre), len(names)))
for i, k in enumerate(pre): R[i, names.index(k)] = 1
w = m.wald_test(R=R); out['evento_tripla_sojicultor_pre_p'] = float(w['pvalue'] if isinstance(w, (dict, pd.Series)) else w.pvalue)
print('pré-tendência tripla binária p =', out['evento_tripla_sojicultor_pre_p'])
json.dump(out, open('resultados/resultados_tripla_2019.json', 'w'), indent=1)
