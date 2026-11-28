"""Tabela 6 e números da seção de pecuária (fronteira legal, mapa de 2004) a partir de resultados/resultados_legal_pecuaria.json.
Uso (dentro de moratoria_soja/): python paper/gera_tabelas_pecuaria.py [pt|en]"""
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
tab('tab6_pecuaria_legal', lin)


N = {'lndiv': r['n_div'], 'lnpec': r['n_pec'], 'lnagr': r['n_agr'],
     'lpasp': n(r['pas_sh_pec'] * 100, 0), 'lsojp': n(r['soj_sh_pec'] * 100, 0), 'lpasa': n(r['pas_sh_agr'] * 100, 0), 'lsoja': n(r['soj_sh_agr'] * 100, 0),
     'lefpec': n(-(np.exp(r['A_pec']['trat']['coef']) - 1) * 100, 0), 'lefpecnove': n(-(np.exp(r['A09_pec']['trat09']['coef']) - 1) * 100, 0),
     'lppecnove': n(r['A09_pec']['trat09']['p'], 3), 'lbagrnove': n(r['A09_agr']['trat09']['coef']),
     'lbintnove': n(r['A09_int_pec']['tri09']['coef']), 'lpintnove': n(r['A09_int_pec']['tri09']['p'], 3), 'lpint': n(r['A_int_pec']['tri_pec']['p'], 2),
     'lbpast': n(r['C_mb_pastagem_ha']['s_pec']['coef']), 'lppast': n(r['C_mb_pastagem_ha']['s_pec']['p'], 2)}
(T / 'numeros_pec.tex').write_text('\n'.join(f'\\newcommand{{\\{k}}}{{{v}}}' for k, v in N.items()) + '\n')
print(N)
