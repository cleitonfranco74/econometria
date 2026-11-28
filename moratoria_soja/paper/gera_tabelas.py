"""Tabelas (paper/tabs[_en]/*.tex) e números do texto (numeros.tex) a partir de resultados/resultados_legal_pecuaria.json.
Uso (dentro de moratoria_soja/): python paper/gera_tabelas.py [pt|en]"""
import sys, json, numpy as np
from pathlib import Path
LANG = sys.argv[1] if len(sys.argv) > 1 else 'pt'; L_ = lambda pt, en: pt if LANG == 'pt' else en
T = Path('paper/tabs' if LANG == 'pt' else 'paper/tabs_en'); T.mkdir(exist_ok=True)
r = json.load(open('resultados/resultados_legal_pecuaria.json'))
def n(x, k=3):
    s = f'{x:,.0f}' if k == 0 else f'{x:.{k}f}'
    if LANG == 'pt': s = s.replace(',', 'X').replace('.', '{,}').replace('X', '.')
    return s.replace('-', '$-$')
def st(p): return '' if p >= .1 else '$^{*}$' if p >= .05 else '$^{**}$' if p >= .01 else '$^{***}$'
def c(d): return n(d['coef']) + st(d['p'])
def e(d): return '(' + n(d['ep']) + ')'
def ef(x): return n((np.exp(x) - 1) * 100, 0) + '\\%'
def tab(nome, linhas): (T / f'{nome}.tex').write_text('\n'.join(linhas) + '\n')

# Tabela 2: descritivas por grupo
tx = r['taxas']
lin = [L_('Municípios', 'Municipalities') + f" & {r['n_pec']} & {r['n_agr']} \\\\",
       L_('Pastagem na área agropecuária, 2003--05 (\\%)', 'Pasture in agricultural area, 2003--05 (\\%)') + f" & {n(r['pas_sh_pec'] * 100, 0)} & {n(r['pas_sh_agr'] * 100, 0)} \\\\",
       L_('Soja na área agropecuária, 2003--05 (\\%)', 'Soy in agricultural area, 2003--05 (\\%)') + f" & {n(r['soj_sh_pec'] * 100, 0)} & {n(r['soj_sh_agr'] * 100, 0)} \\\\", '\\midrule',
       '\\multicolumn{3}{l}{\\textit{' + L_('Desmatamento anual (\\% da vegetação nativa remanescente)', 'Annual deforestation (\\% of remaining native vegetation)') + '}} \\\\']
for am, lab in [(1, L_('Parte legalmente amazônica', 'Legal Amazon portion')), (0, L_('Parte de cerrado', 'Cerrado portion'))]:
    for per, pl in [('pre', '2001--2005'), ('pos', '2006--2016')]:
        lin.append(f"{lab}, {pl} & {n(tx[f'pec1_amaz{am}_{per}'], 2)} & {n(tx[f'pec0_amaz{am}_{per}'], 2)} \\\\")
tab('tab2_descritivas', lin)

# Tabela 3: desenho da divisa legal
def bloco(suf, var, tri, rot):
    a, p_, g = r[f'A{suf}_todos'], r[f'A{suf}_pec'], r[f'A{suf}_agr']; i = r[f'A{suf}_int_pec']
    return ['\\multicolumn{5}{l}{\\textit{' + rot + '}} \\\\',
            L_('Parte legalmente amazônica $\\times$ Pós', 'Legal Amazon portion $\\times$ Post') + f" & {c(a[var])} & {c(p_[var])} & {c(g[var])} & {c(i[var])} \\\\",
            f" & {e(a[var])} & {e(p_[var])} & {e(g[var])} & {e(i[var])} \\\\",
            L_('\\quad $\\times$ Pecuarista', '\\quad $\\times$ Cattle ranching') + f" & & & & {c(i[tri])} \\\\", f" & & & & {e(i[tri])} \\\\",
            L_('Efeito (\\%)', 'Effect (\\%)') + f" & {ef(a[var]['coef'])} & {ef(p_[var]['coef'])} & {ef(g[var]['coef'])} & \\\\"]
lin = bloco('', 'trat', 'tri_pec', L_('Painel A. Pós = 2006 em diante', 'Panel A. Post = 2006 onward')) + ['\\midrule'] + \
      bloco('09', 'trat09', 'tri09', L_('Painel B. Pós = 2009 em diante', 'Panel B. Post = 2009 onward')) + ['\\midrule',
      L_('Municípios', 'Municipalities') + f" & {r['A_todos']['n_mun']} & {r['A_pec']['n_mun']} & {r['A_agr']['n_mun']} & {r['A_int_pec']['n_mun']} \\\\",
      L_('Observações', 'Observations') + f" & {n(r['A_todos']['n'], 0)} & {n(r['A_pec']['n'], 0)} & {n(r['A_agr']['n'], 0)} & {n(r['A_int_pec']['n'], 0)} \\\\"]
tab('tab3_divisa', lin)

# Tabela 4: aptidão à soja
lin = []
for k, lab in [('D_inapta', L_('Terra inapta: parte amazônica $\\times$ Pós', 'Unsuitable land: Amazon portion $\\times$ Post')),
               ('D_apta', L_('Terra apta: parte amazônica $\\times$ Pós', 'Suitable land: Amazon portion $\\times$ Post')),
               ('D_tripla', L_('Tripla: parte amazônica $\\times$ Apta $\\times$ Pós', 'Triple: Amazon portion $\\times$ Suitable $\\times$ Post'))]:
    d = r[k]; v = [x for x in d if isinstance(d[x], dict)][0]
    lin.append(f"{lab} & {c(d[v])} & {e(d[v])} & {n(d[v]['p'])} & {d['n_mun']} & {n(d['n'], 0)} \\\\")
tab('tab4_aptidao', lin)

# Tabela 5: nível do município
cols = [r['B_s'], r['B_pec'], r['B_agr'], r['B_int_pec'], r['B_int_pec_2001']]
lin = [L_('Participação legalmente amazônica $\\times$ Pós', 'Legal Amazon share $\\times$ Post') + ' & ' + ' & '.join(c(x['s']) for x in cols) + ' \\\\',
       ' & ' + ' & '.join(e(x['s']) for x in cols) + ' \\\\',
       L_('\\quad $\\times$ Pecuarista', '\\quad $\\times$ Cattle ranching') + f" & & & & {c(cols[3]['s_pec'])} & {c(cols[4]['s_pec'])} \\\\",
       f" & & & & {e(cols[3]['s_pec'])} & {e(cols[4]['s_pec'])} \\\\", '\\midrule',
       L_('Municípios', 'Municipalities') + ' & ' + ' & '.join(str(x['n_mun']) for x in cols) + ' \\\\',
       L_('Período', 'Period') + ' & 1995--2020 & 1995--2020 & 1995--2020 & 1995--2020 & 2001--2020 \\\\']
tab('tab5_municipio', lin)

N = {'ndiv': r['n_div'], 'npec': r['n_pec'], 'nagr': r['n_agr'], 'npontos': n(r['n_pontos'], 0),
     'efA': n(-(np.exp(r['A_todos']['trat']['coef']) - 1) * 100, 0), 'efAsem': n(-(np.exp(r['A_todos_sem2001']['trat']['coef']) - 1) * 100, 0),
     'efApec': n(-(np.exp(r['A_pec']['trat']['coef']) - 1) * 100, 0), 'efApecsem': n(-(np.exp(r['A_pec_sem2001']['trat']['coef']) - 1) * 100, 0),
     'efApecnove': n(-(np.exp(r['A09_pec']['trat09']['coef']) - 1) * 100, 0), 'pApecnove': n(r['A09_pec']['trat09']['p'], 3),
     'bAagrnove': n(r['A09_agr']['trat09']['coef']), 'pAagrnove': n(r['A09_agr']['trat09']['p'], 2),
     'bintnove': n(r['A09_int_pec']['tri09']['coef']), 'pintnove': n(r['A09_int_pec']['tri09']['p'], 3),
     'bint': n(r['A_int_pec']['tri_pec']['coef']), 'pint': n(r['A_int_pec']['tri_pec']['p'], 2),
     'btripla': n(r['D_tripla']['tri']['coef']), 'ptripla': n(r['D_tripla']['tri']['p'], 2),
     'bBpec': n(r['B_pec']['s']['coef']), 'bBint': n(r['B_int_pec']['s_pec']['coef']), 'pBint': n(r['B_int_pec']['s_pec']['p'], 3),
     'bBintdois': n(r['B_int_pec_2001']['s_pec']['coef']), 'pBintdois': n(r['B_int_pec_2001']['s_pec']['p'], 2), 'pBpre': n(r['evento_B_pre_p'], 4),
     'bpast': n(r['C_mb_pastagem_ha']['s_pec']['coef']), 'ppast': n(r['C_mb_pastagem_ha']['s_pec']['p'], 2),
     'pasp': n(r['pas_sh_pec'] * 100, 0), 'pasa': n(r['pas_sh_agr'] * 100, 0), 'sojp': n(r['soj_sh_pec'] * 100, 0), 'soja': n(r['soj_sh_agr'] * 100, 0)}
(T / 'numeros.tex').write_text('\n'.join(f'\\newcommand{{\\{k}}}{{{v}}}' for k, v in N.items()) + '\n')
print(N)
