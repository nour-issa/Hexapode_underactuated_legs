"""V2.4 « Final_leg_hexa » (tout PLA sauf visserie et antifriction) : export STEP + STL des pieces imprimees (toutes VIOLETTES), assemblages couleur
(au sol, levee, mecanisme pour SolidWorks), masses et nomenclature de la visserie."""
import os, sys, json, math
import cadquery as cq
import yoon_v21_cad as Y, meshes as M

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out_v24'
D_P, D_A = os.path.join(OUT, '2_pieces_a_imprimer'), os.path.join(OUT, '1_assemblages')
VIOLET, NOIR, ACIER, LAITON, PTFE, NYLON, ROUGE = (0.55, 0.30, 0.78), (0.15, 0.15, 0.15), (0.78, 0.79, 0.82), (0.85, 0.65, 0.2), (0.96, 0.96, 0.92), (0.93, 0.91, 0.85), (0.85, 0.33, 0.31)

# nom de fichier, cle, orientation d'impression (face posee : -1 = y min, +1 = y max, 'z' = telle quelle, 'axe' = pointe debout)
PRINTED = [
    ('01_coxa', 'coxa', 'z'), ('02_joue_exterieure', 'joue', +1), ('03_femur', 'femur', -1), ('04_rotor_hanche', 'rotor', -1),
    ('05_tibia', 'tibia', -1), ('06_relais_genou', 'relais', -1), ('07_tarse_pied', 'tarse', -1), ('08_pointe', 'pointe', 'axe'),
    ('09_bielle_entree_femur_cA1', 'bielle_cA1', -1), ('10_bielle_entree_rotor_cA2', 'bielle_cA2', -1), ('11_bielle_tibia_c2', 'bielle_c2', -1),
    ('12_bielle_relais_ca', 'bielle_ca', -1), ('13_bielle_tarse_corps', 'bielle_cb_corps', +1), ('14_bielle_tarse_tige', 'bielle_cb_tige', +1),
    ('15_coulisseau', 'coulisseau', +1), ('16_bride_servo', 'bride_servo', +1),
    ('17_pignon_m1.5_Z14', 'pignon', -1), ('18_bagues_hanche_x2', 'bagues_hanche', -1), ('19_bague_pignon', 'bague_pignon', -1), ('20_galets_x4', 'galets_PLA', -1),
]
PKEYS = {k for _, k, _ in PRINTED}


def col(k):
    if k in PKEYS:
        return VIOLET
    if k.startswith('ron_') or k == 'rondelle_pignon':
        return PTFE
    if k.startswith('dou_') or k == 'douilles_hanche':
        return LAITON
    if k in ('servo_MG996R', 'switch_D2F', 'palonnier'):
        return NOIR
    return ACIER


def exp(s, path, step=True):
    if step:
        cq.exporters.export(s, path + '.step')
    cq.exporters.export(s, path + '.stl', tolerance=0.02, angularTolerance=0.1)


def flat(s, side):
    if side == 'z':
        r = s
    elif side == 'axe':
        r = s.rotate((0, 0, 0), (0, 1, 0), -90)
    else:
        r = s.rotate((0, 0, 0), (1, 0, 0), -90 if side < 0 else 90)
    bb = r.val().BoundingBox()
    return r.translate((-bb.xmin, -bb.ymin, -bb.zmin))


def main():
    os.makedirs(D_P, exist_ok=True); os.makedirs(D_A, exist_ok=True)
    sh = M.shapes()
    masses = {}
    for fn, key, side in PRINTED:
        s = sh[key]
        masses[fn] = round(s.val().Volume() * 1.24e-3, 1)
        exp(s, os.path.join(D_P, fn + '_DROITE'))
        exp(Y.mirror_y(s), os.path.join(D_P, fn + '_GAUCHE'))
        loc = Y.pointe(None) if key == 'pointe' else (s)
        exp(flat(loc, side), os.path.join(D_P, fn + '_DROITE_a_plat'), step=False)
        mir = Y.pointe(None).mirror('XZ') if key == 'pointe' else (Y.mirror_y(s))
        exp(flat(mir, side if side in ('z', 'axe') else -side), os.path.join(D_P, fn + '_GAUCHE_a_plat'), step=False)
    json.dump({'masses_g_PLA_plein': masses, 'conges': M.FILLETS}, open(os.path.join(OUT, 'masses_et_conges.json'), 'w'), indent=1)
    for i, tag in ((Y.ST, 'au_sol'), (Y.UP, 'levee')):
        asm = cq.Assembly(name=f'Final_leg_hexa_{tag}')
        for k, s in sh.items():
            m = M.T(k, i)
            a = math.degrees(math.atan2(m[2][0], m[0][0]))
            asm.add(s.rotate((0, 0, 0), (0, 1, 0), -a).translate((float(m[0][3]), 0, float(m[2][3]))), name=k, color=cq.Color(*col(k)))
        asm.save(os.path.join(D_A, f'Final_leg_hexa_DROITE_{tag}.step'))
    J = list(Y.JOINTS)
    groups = {
        'fixe': ['coxa', 'joue', 'servo_MG996R', 'bague_pignon', 'rondelle_pignon', 'bagues_hanche', 'bride_servo', 'vis_bride', 'galets_PLA', 'vis_galets'],
        'coulisseau_m': ['coulisseau'], 'pignon_m': ['pignon', 'palonnier'],
        'femur_m': ['femur', 'axe_hanche_D8'], 'rotor_m': ['rotor'], 'tibia_m': ['tibia'], 'relais_m': ['relais'],
        'tarse_m': ['tarse', 'pointe', 'ressort_pied', 'switch_D2F', 'vis_pied'],
        'bielle_cA1_m': ['bielle_cA1'], 'bielle_cA2_m': ['bielle_cA2'], 'bielle_c2_m': ['bielle_c2'], 'bielle_ca_m': ['bielle_ca'],
        'bielle_cb_m': ['bielle_cb_corps', 'bielle_cb_tige'],
    }
    anc = {'coulisseau': 'coulisseau_m', 'femur': 'femur_m', 'rotor': 'rotor_m', 'tibia': 'tibia_m', 'relais': 'relais_m', 'tarse': 'tarse_m'}
    for k in J:                                     # visserie de l'articulation avec la piece ancre
        groups[anc[Y.ANCHOR[k]]] += [f'vis_{k}', f'ron_{k}'] + ([f'ecr_{k}'] if k in Y.NUT_JOINTS else [])
    asm = cq.Assembly(name='Final_leg_hexa_meca')
    for g, ks in groups.items():
        sub = cq.Assembly(name=g)
        for k in ks:
            sub.add(sh[k], name=k, color=cq.Color(*col(k)))
        asm.add(sub, name=g)
    asm.save(os.path.join(D_A, 'Final_leg_hexa_DROITE_meca.step'))
    print(masses, round(sum(masses.values()), 1))
    print(M.FILLETS)


if __name__ == '__main__':
    main()
