"""V2.4 : assemblages avec les pieces a ACHETER (hors vis, servo, switch) en VERT."""
import os, math, sys
import cadquery as cq
import export_v24 as E, meshes as M, yoon_v21_cad as Y
VERT = (0.15, 0.70, 0.30)
ACHAT = {'rondelle_pignon', 'ressort_pied', 'ressort_cb'}
def col(k):
    if k in ACHAT or k.startswith('ron_') or k.startswith('dou_'):
        return VERT
    return E.col(k)
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
sh = M.shapes()
for i, tag in ((Y.ST, 'au_sol'), (Y.UP, 'levee')):
    asm = cq.Assembly(name=f'Final_leg_hexa_{tag}')
    for k, s in sh.items():
        m = M.T(k, i); a = math.degrees(math.atan2(m[2][0], m[0][0]))
        asm.add(s.rotate((0, 0, 0), (0, 1, 0), -a).translate((float(m[0][3]), 0, float(m[2][3]))), name=k, color=cq.Color(*col(k)))
    asm.save(os.path.join(OUT, f'Final_leg_hexa_DROITE_{tag}_achats_en_vert.step'))
print('ok', sorted(k for k in sh if col(k) == VERT))
