"""Figura 6: estudo de evento na fronteira legal (mapa de 2004) por atividade predominante.
Uso (dentro de moratoria_soja/): python paper/figuras_pecuaria.py [pt|en]"""
import sys, json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
LANG = sys.argv[1] if len(sys.argv) > 1 else 'pt'; T = lambda pt, en: pt if LANG == 'pt' else en
F = Path('paper/figs' if LANG == 'pt' else 'paper/figs_en'); F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family': 'serif', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
r = json.load(open('resultados/resultados_legal_pecuaria.json'))
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.axhline(0, color='grey', lw=.7); ax.axvline(2005.5, color='grey', ls=':', lw=.8)
for k, cor, lab, dl in [('evento_A_pec', '#8c510a', T('Municípios pecuaristas', 'Cattle-ranching municipalities'), -.12),
                        ('evento_A_agr', '#1f4e79', T('Municípios agrícolas', 'Cropland municipalities'), .12)]:
    e = r[k]; ax.errorbar(np.array([x['ano'] for x in e]) + dl, [x['coef'] for x in e], yerr=1.96 * np.array([x['ep'] for x in e]),
                          fmt='o', ms=3.5, color=cor, capsize=2, lw=.9, label=lab)
ax.set_ylabel(T('Coeficiente Poisson (log), IC 95%', 'Poisson coefficient (log), 95% CI'))
ax.legend(frameon=False, fontsize=7.5, loc='lower left'); fig.tight_layout(); fig.savefig(F / 'fig6_evento_pecuaria.pdf'); plt.close()
