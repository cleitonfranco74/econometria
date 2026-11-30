"""Tabela 9 (cronologia: moratória x crédito) e números do texto, a partir de resultados/resultados_cronologia.json.
Uso (dentro de moratoria_soja/): python paper/gera_tabelas_cronologia.py [pt|en]"""
import sys, json, numpy as np
from pathlib import Path
LANG = sys.argv[1] if len(sys.argv) > 1 else 'pt'; L_ = lambda pt, en: pt if LANG == 'pt' else en
T = Path('paper/tabs' if LANG == 'pt' else 'paper/tabs_en'); r = json.load(open('resultados/resultados_cronologia.json'))
def n(x, k=3):
    s = f'{x:.{k}f}'
    if LANG == 'pt': s = s.replace('.', '{,}')
    return s.replace('-', '$-$')
def st(p): return '' if p >= .1 else '$^{*}$' if p >= .05 else '$^{**}$' if p >= .01 else '$^{***}$'
def ef(x): return n((np.exp(x) - 1) * 100, 0) + '\\%'
lin = []
for pref, rot in [('mb2019', L_('Painel A. Partes pelo mapa de 2019 (MapBiomas col. 11, hectares), 1998--2020', 'Panel A. Portions by the 2019 map (MapBiomas col. 11, hectares), 1998--2020')),
                  ('pontos2004', L_('Painel B. Partes pelo mapa legal de 2004 (pontos, taxa), 2001--2016', 'Panel B. Portions by the legal 2004 map (points, rate), 2001--2016'))]:
    if lin: lin.append('\\midrule')
    lin.append('\\multicolumn{4}{l}{\\textit{' + rot + '}} \\\\')
    cols = [r[f'{pref}_{g}'] for g in ['todos', 'pec', 'agr']]
    for k, lab in [('p1', L_('Parte amazônica $\\times$ 2006--2008', 'Amazon portion $\\times$ 2006--2008')), ('p2', L_('Parte amazônica $\\times$ 2009 em diante', 'Amazon portion $\\times$ 2009 onward'))]:
        lin.append(lab + ' & ' + ' & '.join(n(c[k]['coef']) + st(c[k]['p']) for c in cols) + ' \\\\')
        lin.append(' & ' + ' & '.join('(' + n(c[k]['ep']) + ')' for c in cols) + ' \\\\')
    lin.append(L_('$p$ (2006--08 = 2009+)', '$p$ (2006--08 = 2009+)') + ' & ' + ' & '.join((L_('$<$0{,}001', '$<$0.001') if c['p_igual'] < .001 else n(c['p_igual'])) for c in cols) + ' \\\\')
    lin.append(L_('Municípios', 'Municipalities') + ' & ' + ' & '.join(str(c['n_mun']) for c in cols) + ' \\\\')
(T / 'tab7_cronologia.tex').write_text('\n'.join(lin) + '\n')
m, p = r['mb2019_todos'], r['pontos2004_todos']; mp, pp = r['mb2019_pec'], r['pontos2004_pec']
N = {'crA': ef(m['p1']['coef']).replace('\\%', ''), 'crB': ef(m['p2']['coef']).replace('\\%', ''), 'crAleg': ef(p['p1']['coef']).replace('\\%', ''),
     'crBleg': ef(p['p2']['coef']).replace('\\%', ''), 'crBpec': ef(mp['p2']['coef']).replace('\\%', ''), 'crBlegpec': ef(pp['p2']['coef']).replace('\\%', ''),
     'crpig': L_('$<$0{,}001', '$<$0.001') if m['p_igual'] < .001 else n(m['p_igual'], 3), 'crpiglegpec': n(pp['p_igual'], 3), 'crpiglegtodos': n(p['p_igual'], 3)}
(T / 'numeros_cron.tex').write_text('\n'.join(f'\\newcommand{{\\{k}}}{{{v}}}' for k, v in N.items()) + '\n'); print(N)
