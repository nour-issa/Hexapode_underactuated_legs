"""Maillages des pieces (pose au sol) + matrices de pose 4x4 pour les 61 poses (verifications et visionneuse)."""
import math, numpy as np, trimesh
import cadquery as cq
import yoon_v21_cad as Y

FIXED = ['coxa', 'joue', 'servo_MG996R', 'bague_pignon', 'rondelle_pignon', 'bride_servo', 'vis_bride', 'galets_PLA', 'vis_galets']
MOVING = ['femur', 'rotor', 'relais', 'tibia', 'tarse', 'pointe', 'ressort_pied', 'switch_D2F', 'vis_pied', 'bielle_cA1', 'bielle_cA2', 'bielle_c2', 'bielle_ca',
          'bielle_cb_corps', 'bielle_cb_tige', 'ressort_cb', 'coulisseau', 'pignon', 'palonnier']


PRINTED_KEYS = ['coxa', 'joue', 'femur', 'rotor', 'relais', 'tibia', 'tarse', 'pointe', 'bielle_cA1', 'bielle_cA2', 'bielle_c2',
                'bielle_ca', 'bielle_cb_corps', 'bielle_cb_tige', 'coulisseau', 'bride_servo', 'pignon']
FILLETS = {}
_CACHE = {}


def shapes():
    if 'sh' in _CACHE:
        return dict(_CACHE['sh'])
    sh = _shapes()
    for k in PRINTED_KEYS:                       # V2.2 : conges sur les coins vifs des pieces imprimees
        if k == 'pignon':                        # V2.3 : profil d'engrenage taille, pas de conge
            FILLETS[k] = (0.0, (0, 0))
            continue
        sh[k], r, n = Y.arrondi(sh[k], exclure=Y.hors_dentures if k == 'coulisseau' else (Y.pres_ecrou if k in ('femur', 'relais', 'tarse', 'rotor', 'tibia') else None))
        FILLETS[k] = (r, n)
    for k in ('bielle_cA1', 'bielle_cA2', 'bielle_c2', 'bielle_ca'):     # V2.4f : chanfreins esthetiques
        sh[k] = Y.chanfrein_contour(sh[k])
    _CACHE['sh'] = sh
    return dict(sh)


def _shapes():
    cb = Y.bielle_cb()
    return {'coxa': Y.coxa(), 'joue': Y.joue(), 'servo_MG996R': Y.servo_block(), 'bague_pignon': Y.bague_pignon(), 'rondelle_pignon': Y.rondelle_pignon(), 'galets_PLA': Y.galets(), 'vis_galets': Y.vis_galets(),
            'bride_servo': Y.bride_servo(), 'vis_bride': Y.vis_bride(),
            'femur': Y.femur(), 'rotor': Y.rotor(), 'relais': Y.relais(), 'tibia': Y.tibia(), 'tarse': Y.tarse(), 'pointe': Y.pointe(), 'ressort_pied': Y.ressort_pied(), 'switch_D2F': Y.switch_d2f(), 'vis_pied': Y.vis_pied(),
            'bielle_cA1': Y.bielle_cA1(), 'bielle_cA2': Y.bielle_cA2(), 'bielle_c2': Y.bielle_c2(), 'bielle_ca': Y.bielle_ca(),
            'bielle_cb_corps': cb[0], 'bielle_cb_tige': cb[1], 'ressort_cb': Y.ressort_cb(), 'coulisseau': Y.coulisseau(),
            'pignon': Y.pignon(), 'palonnier': Y.palonnier(), 'axe_hanche_D8': Y.vis_hanche(), 'bagues_hanche': Y.bagues_hanche(),
            **{f'vis_{k}': Y.vis(k) for k in Y.JOINTS}, **{f'ron_{k}': Y.rondelles(k) for k in Y.JOINTS},
            **{f'ecr_{k}': Y.ecrou(k) for k in Y.NUT_JOINTS}}


def to_mesh(s, tol=0.05, ang=0.2):
    vs, fs = s.val().tessellate(tol, ang)
    return trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in vs]), np.array(fs), process=True)


def T(name, i):
    """Matrice 4x4 : pose au sol -> pose i."""
    M = np.eye(4)
    if name in FIXED or name == 'bagues_hanche':
        return M
    if name == 'axe_hanche_D8':
        name = 'femur'
    elif name in ('capot_switch', 'vis_capot'):
        name = 'tarse'
    elif name[:4] == 'ecr_':                       # V2.4 : ecrou hexagonal -> tourne avec sa piece ancre
        name = Y.ANCHOR[name[4:]]
    elif name[:4] in ('vis_', 'ron_', 'dou_') and name != 'vis_pied':
        d = Y.sub(Y.P(i, name[4:]), Y.S[name[4:]])
        M[0, 3], M[2, 3] = d
        return M
    if name in ('coulisseau', 'chariot_MGN7C', 'cremaillere'):
        d = Y.sub(Y.P(i, 'A'), Y.S['A'])
        M[0, 3], M[2, 3] = d
        return M
    if name in ('pignon', 'palonnier'):
        s = Y.norm(Y.sub(Y.P(i, 'A'), Y.S['A']))
        ang, c, t = -math.degrees(s / Y.R_PIN), Y.PIN_UV, (0, 0)   # la cremaillere remonte de s : le pignon tourne de -s/R (sens u -> v)
    else:
        ang, c, t = Y.pose_tf(name, i)
    x, z = Y.uv2x(c)
    a = math.radians(ang)
    # rotation dans le plan xz, de x vers z, autour de (x, z)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    M2 = np.eye(4)
    M2[np.ix_([0, 2], [0, 2])] = R
    off = np.array([x, z]) - R @ np.array([x, z]) + np.array(t)
    M2[0, 3], M2[2, 3] = off
    return M2
