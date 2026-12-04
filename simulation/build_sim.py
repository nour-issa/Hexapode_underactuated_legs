"""Builds leg_sim.html: an interactive 3D kinematic simulation of the Final_leg_hexa V2.4f leg (DROITE).

The leg is a 1-DOF closed-chain linkage (slider A driven by the MG996R via pinion/rack), so it cannot be described
as a URDF tree for Gazebo. Instead this script:
  1. reads the joint axes (screws vis_A, vis_C1, ...) from the CAD STEP files (ground pose + lifted pose),
  2. embeds the printed-part STLs (assembly frame, ground pose) into one HTML file,
  3. the page solves the linkage (circle intersections) for any slider position 0..15 mm and moves every part.

Run:  python3 build_sim.py      ->  leg_sim.html (open it in a browser; needs internet for three.js from a CDN)
"""
import base64, json, os, re, struct, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASM = os.path.join(ROOT, '1_assemblages')
STL = os.path.join(ROOT, '2_pieces_a_imprimer')
JOINT_NAMES = ['A', 'C1', 'C2', 'D', 'G', 'P2', 'P3', 'Q2', 'Q3', 'Q4', 'Q5']


def read_step(path):
    txt = open(path).read()
    ent = {int(m.group(1)): m.group(2) for m in re.finditer(r'#(\d+)\s*=\s*(.*?);\s*\n', txt, re.S)}
    prods = sorted((i, re.search(r"PRODUCT\('([^']*)'", e).group(1)) for i, e in ent.items() if e.startswith('PRODUCT('))
    pids = [p[0] for p in prods]

    def owner(i):
        j = np.searchsorted(pids, i, side='right') - 1
        return prods[j][1] if j >= 0 else None

    def pt(ref):
        nums = re.findall(r'[-\d.Ee+]+', ent[int(ref[1:])].split('(', 2)[2])
        return tuple(float(x) for x in nums[:3])

    cyl = collections.defaultdict(list)     # part -> [(x, z, r)] for cylinders whose axis is along y
    sph = collections.defaultdict(list)     # part -> [(center, axis, r)]
    for i, e in ent.items():
        if e.startswith('CYLINDRICAL_SURFACE') or e.startswith('SPHERICAL_SURFACE'):
            refs = re.findall(r'#\d+', e)
            r = float(e.rsplit(',', 1)[1].strip(' )'))
            ar = re.findall(r'#\d+', ent[int(refs[0][1:])])
            p, d = pt(ar[0]), pt(ar[1])
            if e.startswith('SPHERICAL'):
                sph[owner(i)].append((p, d, r))
            elif abs(abs(d[1]) - 1) < 1e-6:
                cyl[owner(i)].append((p[0], p[2], r))
    return cyl, sph


def joints(cyl):
    out = {'B': cyl['axe_hanche_D8'][0][:2]}
    for k in JOINT_NAMES:
        out[k] = cyl['vis_' + k][0][:2]
    return out


def foot_tip(sph):
    c, d, r = sph['pointe'][0]
    return (c[0] + d[0] * r, c[2] + d[2] * r)      # bottom of the D12 ball


def stl_b64(fn):
    d = open(os.path.join(STL, fn), 'rb').read()
    n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84 + 50 * n], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    q = np.round(a['v'].reshape(-1) * 100).astype('<i2')       # 0.01 mm resolution, fits +-327 mm
    return base64.b64encode(q.tobytes()).decode()


# part -> (STL file, body that carries it, colour group)
PARTS = {
    'coxa': ('01_coxa', 'fixed', 'struct'), 'joue': ('02_joue_exterieure', 'fixed', 'struct'),
    'bride_servo': ('16_bride_servo', 'fixed', 'struct'), 'galets': ('20_galets_x4', 'fixed', 'meca'),
    'bagues_hanche': ('18_bagues_hanche_x2', 'fixed', 'meca'), 'bague_pignon': ('19_bague_pignon', 'fixed', 'meca'),
    'femur': ('03_femur', 'femur', 'struct'), 'rotor': ('04_rotor_hanche', 'rotor', 'meca'),
    'tibia': ('05_tibia', 'tibia', 'struct'), 'relais': ('06_relais_genou', 'relais', 'meca'),
    'tarse': ('07_tarse_pied', 'tarse', 'struct'), 'pointe': ('08_pointe', 'tarse', 'tip'),
    'bielle_cA1': ('09_bielle_entree_femur_cA1', 'cA1', 'meca'), 'bielle_cA2': ('10_bielle_entree_rotor_cA2', 'cA2', 'meca'),
    'bielle_c2': ('11_bielle_tibia_c2', 'c2', 'meca'), 'bielle_ca': ('12_bielle_relais_ca', 'ca', 'meca'),
    'bielle_cb_corps': ('13_bielle_tarse_corps', 'cb', 'meca'), 'bielle_cb_tige': ('14_bielle_tarse_tige', 'cb', 'meca'),
    'coulisseau': ('15_coulisseau', 'slider', 'meca'), 'pignon': ('17_pignon_m1.5_Z14', 'pinion', 'meca'),
}


def main():
    cyl_g, sph_g = read_step(os.path.join(ASM, 'Final_leg_hexa_DROITE_meca.step'))
    cyl_u, _ = read_step(os.path.join(ASM, 'Final_leg_hexa_DROITE_levee.step'))
    S, U = joints(cyl_g), joints(cyl_u)
    S['F'] = foot_tip(sph_g)
    S['PIN'] = cyl_g['pignon'][0][:2]
    model = {'S': S, 'A_up': U['A'], 'U': U, 'R_pin': 10.5, 'stroke': 15.0,
             'parts': {k: {'body': b, 'grp': g, 'data': stl_b64(f + '_DROITE.stl')} for k, (f, b, g) in PARTS.items()}}
    html = open(os.path.join(HERE, 'leg_sim_template.html')).read().replace('/*__MODEL__*/null', json.dumps(model))
    out = os.path.join(HERE, 'leg_sim.html')
    open(out, 'w').write(html)
    print('joints (ground pose, x z mm):', {k: tuple(round(c, 2) for c in v) for k, v in S.items()})
    print('wrote', out, round(os.path.getsize(out) / 1e6, 1), 'MB')


if __name__ == '__main__':
    main()
