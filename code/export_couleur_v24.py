"""V2.4 : assemblage au sol avec CODE COULEUR + transparence des pieces qui cachent le mecanisme.
Violet = imprime inchange ; Rouge = imprime modifie / nouveau V2.4 ; Vert = achat antifriction (douilles, rondelles PTFE, ressorts) ;
Gris acier = vis / ecrous ; Noir = servo, palonnier, switch."""
import math, sys
import cadquery as cq
import meshes as M, yoon_v21_cad as Y, export_v24 as E
BLEU = (0.20, 0.45, 0.90)
VIOLET, ROUGE, VERT, ACIER, NOIR = (0.55, 0.30, 0.78), (0.90, 0.12, 0.12), (0.15, 0.70, 0.30), (0.62, 0.64, 0.68), (0.12, 0.12, 0.12)
MODIF = {'coxa', 'joue', 'femur', 'relais', 'tarse', 'pointe', 'bielle_cb_corps', 'bielle_cb_tige', 'coulisseau', 'pignon', 'bride_servo', 'rotor', 'tibia'}
TRANSP = {'coxa', 'joue', 'bride_servo', 'femur', 'tarse', 'bielle_cb_corps'}
ACHAT = {'rondelle_pignon', 'ressort_pied', 'ressort_cb'}
ORANGE = (0.98, 0.55, 0.10)
# V2.4f (demo) : 2 filaments -> la MECANIQUE (tout ce qui bouge pour lever la patte) en orange, la STRUCTURE en bleu
MECA = {'coulisseau', 'pignon', 'bielle_cA1', 'bielle_cA2', 'bielle_c2', 'bielle_ca', 'bielle_cb_corps', 'bielle_cb_tige', 'rotor', 'relais', 'galets_PLA'}
DEMO = False
def col(k):
    if k in E.PKEYS:
        c = ORANGE if (DEMO and k in MECA) else BLEU                                   # V2.4b : tout est reimprime -> toutes les pieces PLA en bleu
    elif k in ACHAT or k[:4] in ('ron_', 'dou_'):
        c = VERT
    elif k in ('servo_MG996R', 'switch_D2F', 'palonnier'):
        c = NOIR
    else:
        c = ACIER
    return cq.Color(*c, 0.35 if k in TRANSP else 1.0)
sh = M.shapes()
for DEMO, nom, i, tag in ((False, 'bleu', Y.ST, 'au_sol'), (False, 'bleu', Y.UP, 'levee'), (True, 'demo_2couleurs', Y.ST, 'au_sol'), (True, 'demo_2couleurs', Y.UP, 'levee')):
    asm = cq.Assembly(name=f'Final_leg_hexa_V2_4_{nom}_{tag}')
    for k, s in sh.items():
        m = M.T(k, i); a = math.degrees(math.atan2(m[2][0], m[0][0]))
        asm.add(s.rotate((0, 0, 0), (0, 1, 0), -a).translate((float(m[0][3]), 0, float(m[2][3]))), name=k, color=col(k))
    asm.save(f'{sys.argv[1]}/Final_leg_hexa_DROITE_V2_4f_{nom}_{tag}.step')
print('ok')
