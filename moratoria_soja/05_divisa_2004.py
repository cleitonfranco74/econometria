"""Refaz o desenho da divisa com o mapa de biomas do IBGE de 2004 (o da Moratória da Soja).
Os rasters do MapBiomas só saem pelo Google Earth Engine; por isso: (1) pontos de Heilmayr et al. (2020), cujo campo de bioma segue o
mapa de 2004 (verificado em 05a: ex. Juína 49% dos pontos na Amazônia; mapa 2004 = 50%, 2019 = 84%); (2) MapBiomas col. 11
(partes pelo mapa de 2019) só nos municípios em que a divisa quase não mudou; (3) teste no nível do município: participação
amazônica pelo mapa de 2004 contra a de 2019. Uso (dentro de moratoria_soja/): python 05_divisa_2004.py"""
import json, numpy as np, pandas as pd, pyfixest as pf, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
D = Path('dados/processados'); RS = Path('resultados')
b = pd.read_csv(D / 'municipios_biomas_2004_2019.csv')
for a in [2004, 2019]:                        # participação na área terrestre Amazônia + Cerrado (remove água costeira do mapa de 2004)
    b[f'a{a}'] = b[f'amz_{a}'] / (b[f'amz_{a}'] + b[f'cer_{a}']).clip(lower=1e-9)
    b[f'div{a}'] = (b[f'amz_{a}'] >= .05) & (b[f'cer_{a}'] >= .05)
b['delta'] = (b.a2004 - b.a2019).abs()
estavel = set(b[b.div2004 & b.div2019 & (b.delta < .05)].code_muni)
div04 = set(b[b.div2004].code_muni)
out = {'n_divisa_2004': len(div04), 'n_divisa_2019': int(b.div2019.sum()), 'n_ambos': int((b.div2004 & b.div2019).sum()),
       'n_estaveis': len(estavel), 'delta_medio_divisa2019': float(b.delta[b.div2019].mean())}
print(out)

def res(nome, m, coef):
    t = m.tidy().loc[coef]; r = dict(coef=float(t.Estimate), ep=float(t['Std. Error']), p=float(t['Pr(>|t|)']),
                                     efeito=float(np.exp(t.Estimate) - 1), n=int(m._N))
    print(f"{nome:70s} {r['coef']:+.3f} ({r['ep']:.3f}) p={r['p']:.3f} {r['efeito']:+.0%} N={r['n']}"); out[nome] = r

# (1) pontos (mapa 2004): divisa de 2004
p = pd.read_csv(D / 'pontos_aptidao.csv.gz').dropna(subset=['municcode'])
def cel(pts):
    rows = []
    for (m, am), s in pts.groupby(['municcode', 'biome']):
        dy = s.mb2_y_defor.value_counts(); r = len(s)
        for t in range(2001, 2017):
            y = int(dy.get(t, 0)); rows.append((m, am, t, y, r)); r -= y
    c = pd.DataFrame(rows, columns=['mun', 'amaz', 'ano', 'y', 'risco']); c = c[c.risco > 0].copy()
    c['lrisco'] = np.log(c.risco); c['trat'] = c.amaz * (c.ano >= 2006)
    c['cel'] = c.mun.astype(str) + '_' + c.amaz.astype(str); c['mun_ano'] = c.mun.astype(str) + '_' + c.ano.astype(str)
    return c
for nome, conj in [('Pontos (mapa 2004), divisa 2004', div04), ('Pontos (mapa 2004), divisa estável', estavel)]:
    c = cel(p[p.municcode.isin(conj)])
    res(nome, pf.fepois('y ~ trat | cel + mun_ano', data=c, offset='lrisco', vcov={'CRV1': 'mun'}), 'trat')
    res(nome + ', sem 2001', pf.fepois('y ~ trat | cel + mun_ano', data=c[c.ano > 2001], offset='lrisco', vcov={'CRV1': 'mun'}), 'trat')

# (2) MapBiomas col. 11 (partes pelo mapa 2019)
d = pd.read_csv(D / 'painel_municipio_bioma_ano.csv')
d['trat'] = d.parte_amazonia * d.pos_2006; d['mb'] = d.cod_ibge.astype(str) + d.bioma
d['ma'] = d.cod_ibge.astype(str) + '_' + d.ano.astype(str)
f = 'desmat_prim_ha ~ trat | mb + ma'
for nome, s in [('MapBiomas 11 (mapa 2019), todos da divisa 2019, 1995-2020', d[d.ano <= 2020]),
                ('MapBiomas 11, todos da divisa 2019, 2001-2016', d[d.ano.between(2001, 2016)]),
                ('MapBiomas 11, divisa estável, 1995-2020', d[d.cod_ibge.isin(estavel) & (d.ano <= 2020)]),
                ('MapBiomas 11, divisa estável, 2001-2016', d[d.cod_ibge.isin(estavel) & d.ano.between(2001, 2016)])]:
    res(nome, pf.fepois(f, data=s, vcov={'CRV1': 'cod_ibge'}), 'trat')
# mesma métrica dos pontos (taxa sobre vegetação nativa restante) no MapBiomas: exposição = vegetação natural da parte no ano anterior
d = d.sort_values(['cod_ibge', 'bioma', 'ano']); d['nat_lag'] = d.groupby(['cod_ibge', 'bioma']).natural_ha.shift()
e = d[d.ano.between(2001, 2016) & (d.nat_lag > 0)].copy(); e['lrisco'] = np.log(e.nat_lag)
res('MapBiomas 11, divisa 2019, 2001-2016, taxa (exposição = veg. natural t-1)',
    pf.fepois(f, data=e, offset='lrisco', vcov={'CRV1': 'cod_ibge'}), 'trat')
res('MapBiomas 11, divisa estável, 2001-2016, taxa', pf.fepois(f, data=e[e.cod_ibge.isin(estavel)], offset='lrisco', vcov={'CRV1': 'cod_ibge'}), 'trat')

# (3) município inteiro: participação amazônica 2004 vs 2019 (municípios da divisa por qualquer dos mapas)
A = pd.read_csv(D / 'painel_municipio_ano.csv', usecols=['cod_ibge', 'ano', 'uf', 'desmat_prim_ha'])
A = A.merge(b[['code_muni', 'a2004', 'a2019', 'div2004', 'div2019']], left_on='cod_ibge', right_on='code_muni')
A = A[(A.div2004 | A.div2019) & (A.ano <= 2020)].copy()
A['pos'] = (A.ano >= 2006).astype(int); A['s04_pos'] = A.a2004 * A.pos; A['s19_pos'] = A.a2019 * A.pos
A['uf_ano'] = A.uf + '_' + A.ano.astype(str)
for nome, fm, k in [('Município: participação 2004 x pós', 'desmat_prim_ha ~ s04_pos | cod_ibge + uf_ano', 's04_pos'),
                    ('Município: participação 2019 x pós', 'desmat_prim_ha ~ s19_pos | cod_ibge + uf_ano', 's19_pos'),
                    ('Município: 2004 e 2019 juntas, coef. 2004', 'desmat_prim_ha ~ s04_pos + s19_pos | cod_ibge + uf_ano', 's04_pos'),
                    ('Município: 2004 e 2019 juntas, coef. 2019', 'desmat_prim_ha ~ s04_pos + s19_pos | cod_ibge + uf_ano', 's19_pos')]:
    res(nome, pf.fepois(fm, data=A, vcov={'CRV1': 'cod_ibge'}), k)
out['n_municipios_teste3'] = int(A.cod_ibge.nunique())
json.dump(out, open(RS / 'resultados_divisa_2004.json', 'w'), indent=1)
