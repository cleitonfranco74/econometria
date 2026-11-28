"""Gera as tabelas (paper/tabs/*.tex) e os números citados no texto (paper/tabs/numeros.tex) a partir de resultados/*.json.
Uso (dentro de moratoria_soja/): python paper/gera_tabelas.py"""
import json, numpy as np
from pathlib import Path
R = Path('resultados'); T = Path('paper/tabs')
pre = json.load(open(R / 'resultados_preliminares.json')); apt = json.load(open(R / 'resultados_aptidao.json'))
d04 = json.load(open(R / 'resultados_divisa_2004.json')); pec = json.load(open(R / 'resultados_pecuaria.json'))
did = pre['did']
def n(x, k=3):
    if k == 0: return f'{x:,.0f}'.replace(',', '.').replace('-', '$-$')
    return f'{x:.{k}f}'.replace('.', '{,}').replace('-', '$-$')
def est(p):
    s = '' if p >= .1 else '$^{*}$' if p >= .05 else '$^{**}$' if p >= .01 else '$^{***}$'; return s
def cel(c, e, p): return n(c) + est(p), '(' + n(e) + ')'
def ef(c): return n((np.exp(c) - 1) * 100, 0) + '\\%'
def g(r): return r['coef'], r.get('ep', r.get('se')), r['p']
def tab(nome, linhas): (T / f'{nome}.tex').write_text('\n'.join(linhas) + '\n')

# Tabela 2: desenho da divisa, fronteira ecológica (mapa 2019) x legal (mapa 2004)
k = 'Divisa (Poisson), EF município×bioma e município×ano'
cols = [(did[k]['coef'], did[k]['se'], did[k]['p'], did[k]['n'], '1998--2020'),
        (*g(d04['MapBiomas 11, todos da divisa 2019, 2001-2016']), d04['MapBiomas 11, todos da divisa 2019, 2001-2016']['n'], '2001--2016'),
        (*g(d04['MapBiomas 11, divisa estável, 2001-2016']), d04['MapBiomas 11, divisa estável, 2001-2016']['n'], '2001--2016'),
        (*g(d04['Pontos (mapa 2004), divisa 2004']), d04['Pontos (mapa 2004), divisa 2004']['n'], '2001--2016'),
        (*g(d04['Pontos (mapa 2004), divisa 2004, sem 2001']), d04['Pontos (mapa 2004), divisa 2004, sem 2001']['n'], '2002--2016'),
        (*g(d04['Pontos (mapa 2004), divisa estável']), d04['Pontos (mapa 2004), divisa estável']['n'], '2001--2016')]
L = ['Parte amazônica $\\times$ Pós-2006 & ' + ' & '.join(cel(c, e, p)[0] for c, e, p, *_ in cols) + ' \\\\',
     ' & ' + ' & '.join(cel(c, e, p)[1] for c, e, p, *_ in cols) + ' \\\\',
     'Efeito (\\%) & ' + ' & '.join(ef(c) for c, *_ in cols) + ' \\\\', '\\midrule',
     'Mapa que separa as partes & 2019 & 2019 & 2019 & 2004 & 2004 & 2004 \\\\',
     'Municípios & Divisa 2019 & Divisa 2019 & Estáveis & Divisa 2004 & Divisa 2004 & Estáveis \\\\',
     'Dados & \\multicolumn{3}{c}{MapBiomas col. 11 (ha)} & \\multicolumn{3}{c}{Pontos, col. 2 (taxa)} \\\\',
     'Período & ' + ' & '.join(x[4] for x in cols) + ' \\\\',
     'Observações & ' + ' & '.join(f'{x[3]:,}'.replace(',', '.') for x in cols) + ' \\\\']
tab('tab2_divisa', L)

# Tabela 3: fronteira legal x ecológica no nível do município
a, b_, c_, dd = (d04[x] for x in ['Município: participação 2004 x pós', 'Município: participação 2019 x pós',
                                  'Município: 2004 e 2019 juntas, coef. 2004', 'Município: 2004 e 2019 juntas, coef. 2019'])
L = ['Participação amazônica, mapa 2004 $\\times$ Pós & ' + cel(*g(a))[0] + ' & & ' + cel(*g(c_))[0] + ' \\\\',
     ' & ' + cel(*g(a))[1] + ' & & ' + cel(*g(c_))[1] + ' \\\\',
     'Participação amazônica, mapa 2019 $\\times$ Pós & & ' + cel(*g(b_))[0] + ' & ' + cel(*g(dd))[0] + ' \\\\',
     ' & & ' + cel(*g(b_))[1] + ' & ' + cel(*g(dd))[1] + ' \\\\', '\\midrule',
     f"Municípios & {d04['n_municipios_teste3']} & {d04['n_municipios_teste3']} & {d04['n_municipios_teste3']} \\\\",
     'Observações & ' + ' & '.join(f"{x['n']:,}".replace(',', '.') for x in [a, b_, dd]) + ' \\\\']
tab('tab3_legal_ecologica', L)

# Tabela 4: aptidão à soja
esp = [('Terra inapta: Amazônia $\\times$ Pós', 'div_inapto'), ('Terra apta: Amazônia $\\times$ Pós', 'div_apto'),
       ('Tripla: Amazônia $\\times$ Apta $\\times$ Pós', 'div_tripla'), ('Tripla, Pós a partir de 2009', 'div_tripla09'),
       ('Tripla, sem áreas protegidas e terras indígenas', 'div_tripla_sem_ap'),
       ('Tripla, todos os municípios da Amazônia e do Cerrado', 'tot_tripla')]
L = []
for lab, kk in esp:
    r = apt[kk]; L.append(f"{lab} & {n(r['coef'])}{est(r['p'])} & ({n(r['ep'])}) & {n(r['p'])} & {r['municipios']} & {r['n']:,} \\\\".replace(',', '.') if False else
                          f"{lab} & {n(r['coef'])}{est(r['p'])} & ({n(r['ep'])}) & {n(r['p'])} & {format(r['municipios'], ',').replace(',', '.')} & {format(r['n'], ',').replace(',', '.')} \\\\")
tab('tab4_aptidao', L)
tx = apt['taxas_divisa']
L = []
for am, lab in [(0, 'Cerrado'), (1, 'Amazônia')]:
    for ap, la in [(0, 'inapta'), (1, 'apta')]:
        a0, a1 = tx[f'amaz{am}_apto{ap}_pos0'], tx[f'amaz{am}_apto{ap}_pos1']
        L.append(f"{lab} & {la} & {n(a0, 2)} & {n(a1, 2)} & {n((a1 / a0 - 1) * 100, 0)}\\% \\\\")
tab('tab4b_taxas', L)

# Tabela 5: heterogeneidade por atividade e mecanismo
L = [f"Todos & {pec['todos']['n_mun']} & {cel(*g(pec['todos']))[0]} & {cel(*g(pec['todos']))[1]} & {ef(pec['todos']['coef'])} \\\\",
     f"Predominantemente pecuaristas & {pec['pecuaristas']['n_mun']} & {cel(*g(pec['pecuaristas']))[0]} & {cel(*g(pec['pecuaristas']))[1]} & {ef(pec['pecuaristas']['coef'])} \\\\",
     f"Predominantemente agrícolas & {pec['agricolas']['n_mun']} & {cel(*g(pec['agricolas']))[0]} & {cel(*g(pec['agricolas']))[1]} & {ef(pec['agricolas']['coef'])} \\\\",
     f"Interação: tratamento $\\times$ pecuarista & {pec['todos']['n_mun']} & {cel(*g(pec['interacao']))[0]} & {cel(*g(pec['interacao']))[1]} & \\\\", '\\midrule',
     '\\multicolumn{5}{l}{\\textit{Painel B. Uso da terra na parte amazônica (Poisson, hectares)}} \\\\']
for lab, kk in [('Área de soja', 'Divisa: área de soja'), ('Área de pastagem', 'Divisa: área de pastagem'),
                ('Vegetação natural', 'Divisa: área de vegetação natural')]:
    r = did[kk]; L.append(f"{lab} & 92 & {cel(r['coef'], r['se'], r['p'])[0]} & {cel(r['coef'], r['se'], r['p'])[1]} & {ef(r['coef'])} \\\\")
tab('tab5_pecuaria_mecanismo', L)

# Tabela 1: descritivas
m = pre['medias_2001_05_vs_2009_13']
L = []
for lab, kk, div in [('Área de soja (mil ha)', 'soja_plantada_ha', 1e3), ('Produção de soja (mil t)', 'soja_producao_t', 1e3),
                     ('Desmatamento primário (mil ha)', 'desmat_prim_ha', 1e3)]:
    A, C = m['Amazônia'][kk], m['Cerrado'][kk]
    L.append(f"{lab} & {n(A[0] / div, 0)} & {n(A[1] / div, 0)} & {n((A[1] / A[0] - 1) * 100, 0)}\\% & {n(C[0] / div, 0)} & {n(C[1] / div, 0)} & {n((C[1] / C[0] - 1) * 100, 0)}\\% \\\\")
tab('tab1_descritivas', [x.replace('{,}', '') if False else x for x in L])

# números para o texto
N = {'ndivA': d04['n_divisa_2004'], 'ndivB': d04['n_divisa_2019'], 'nambos': d04['n_ambos'], 'nestaveis': d04['n_estaveis'],
     'deltamedio': n(d04['delta_medio_divisa2019'] * 100, 0), 'efprinc': n(-(np.exp(did[k]['coef']) - 1) * 100, 0),
     'efpontos': n(-(np.exp(d04['Pontos (mapa 2004), divisa 2004']['coef']) - 1) * 100, 0),
     'efpontossem': n(-(np.exp(d04['Pontos (mapa 2004), divisa 2004, sem 2001']['coef']) - 1) * 100, 0),
     'efpontosest': n(-(np.exp(d04['Pontos (mapa 2004), divisa estável']['coef']) - 1) * 100, 0),
     'efmbest': n(-(np.exp(d04['MapBiomas 11, divisa estável, 2001-2016']['coef']) - 1) * 100, 0),
     'efmbcurto': n(-(np.exp(d04['MapBiomas 11, todos da divisa 2019, 2001-2016']['coef']) - 1) * 100, 0),
     'bjuntoE': n(dd['coef']), 'pjuntoE': n(dd['p'], 2), 'bjuntoL': n(c_['coef']), 'pjuntoL': n(c_['p'], 2),
     'tripla': n(apt['div_tripla']['coef']), 'triplap': n(apt['div_tripla']['p'], 2), 'triplaef': n(-(np.exp(apt['div_tripla']['coef']) - 1) * 100, 0),
     'prep': n(apt['evento_pre_p'], 3), 'efpec': n(-(np.exp(pec['pecuaristas']['coef']) - 1) * 100, 0),
     'efagr': n(-(np.exp(pec['agricolas']['coef']) - 1) * 100, 0), 'nagr': pec['agricolas']['n_mun'], 'npec': pec['pecuaristas']['n_mun'],
     'nmunB': d04['n_municipios_teste3']}
(T / 'numeros.tex').write_text('\n'.join(f'\\newcommand{{\\{k}}}{{{v}}}' for k, v in N.items()) + '\n')
print(N)
