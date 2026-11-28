"""Heterogeneidade do desenho da divisa por atividade predominante (pastagem > 50% da área agropecuária em 2003-2005).
Uso (dentro de moratoria_soja/): python 03_heterogeneidade_pecuaria.py  -> resultados/resultados_pecuaria.json"""
import json, pandas as pd, pyfixest as pf, numpy as np
out = {}
d = pd.read_csv('dados/processados/painel_municipio_bioma_ano.csv')
m05 = d[d.ano.between(2003,2005)].groupby('cod_ibge')[['pastagem_ha','agropecuaria_ha','soja_ha']].sum()
m05['pec'] = (m05.pastagem_ha / m05.agropecuaria_ha > 0.5).astype(int)
d = d.merge(m05[['pec']], on='cod_ibge')
d['trat'] = d.parte_amazonia * d.pos_2006
d['mb'] = d.cod_ibge.astype(str)+d.bioma; d['ma'] = d.cod_ibge.astype(str)+'_'+d.ano.astype(str)
d = d[d.ano.between(1995,2020)]
print(m05.pec.value_counts())
for lab, s in [('todos', d), ('pecuaristas', d[d.pec==1]), ('agricolas', d[d.pec==0])]:
    m = pf.fepois('desmat_prim_ha ~ trat | mb + ma', data=s, vcov={'CRV1':'cod_ibge'}); t = m.tidy().loc['trat']
    out[lab] = dict(coef=float(t.Estimate), ep=float(t['Std. Error']), p=float(t['Pr(>|t|)']), n_mun=int(s.cod_ibge.nunique()))
    print(f"{lab:12s} n_mun={s.cod_ibge.nunique():3d} coef={t.Estimate:.3f} se={t['Std. Error']:.3f} efeito={np.exp(t.Estimate)-1:+.0%}")
d['trat_pec'] = d.trat * d.pec
m = pf.fepois('desmat_prim_ha ~ trat + trat_pec | mb + ma', data=d, vcov={'CRV1':'cod_ibge'}); t = m.tidy(); print(t[['Estimate','Std. Error','Pr(>|t|)']])
out['interacao'] = dict(coef=float(t.loc['trat_pec','Estimate']), ep=float(t.loc['trat_pec','Std. Error']), p=float(t.loc['trat_pec','Pr(>|t|)']))
json.dump(out, open('resultados/resultados_pecuaria.json', 'w'), indent=1)
