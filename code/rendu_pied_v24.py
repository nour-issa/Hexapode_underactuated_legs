import math, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import trimesh, yoon_v21_cad as Y, meshes as M
d = Y.foot_dims(); u = Y._ax_tarse()
parts = {'tarse': (Y.tarse(), '#b9b9c4'), 'pointe': (Y.pointe(), '#8a4fd8'), 'ressort': (Y.ressort_pied(), '#2bb34a'),
         'switch': (Y.switch_d2f(), '#333333'), 'vis': (Y.vis_pied(), '#777777')}
mesh = {k: M.to_mesh(s, 0.05, 0.1) for k, (s, c) in parts.items()}
fig, axs = plt.subplots(1, 2, figsize=(12, 7), dpi=130)
for ax, push, tit in ((axs[0], 0, 'Pied en l\'air'), (axs[1], Y.COURSE, 'Pied appuyé (pointe enfoncée 1,5 mm)')):
    for k, (s, c) in parts.items():
        m = mesh[k].copy()
        if k in ('pointe',):
            m.apply_translation([-u[0] * push, 0, -u[1] * push])
        sec = m.section(plane_origin=[0, Y.Y_FAX, 0], plane_normal=[0, 1, 0])
        if sec is None: continue
        for e in sec.discrete:
            ax.fill(e[:, 0], e[:, 2], color=c, alpha=0.9 if k != 'tarse' else 0.6, lw=0.6, ec='k')
    x0, z0 = Y.uv2x(Y.S['G'])
    def P(sv): return x0 + u[0] * sv, z0 + u[1] * sv
    a, b = P(d['sleeve_end']), P(d['shoulder'] - push)
    ax.annotate('', a, b, arrowprops=dict(arrowstyle='<->', color='red', lw=1.5))
    ax.text((a[0] + b[0]) / 2 + 7, (a[1] + b[1]) / 2, f"jeu {d['shoulder'] - push - d['sleeve_end']:.1f} mm", color='red', fontsize=12, weight='bold')
    ax.set_title(tit, fontsize=13); ax.set_aspect('equal'); ax.axis('off')
    c = P((d['sw_base'] + d['L']) / 2); ax.set_xlim(c[0] - 35, c[0] + 35); ax.set_ylim(c[1] - 30, c[1] + 30)
fig.text(0.5, 0.03, 'Gris = tarse   Violet = pointe   Vert = ressort de rappel (à acheter)   Noir = switch D2F', ha='center', fontsize=12)
plt.tight_layout(rect=(0, 0.06, 1, 1)); plt.savefig('pied_v24.png')
