"""Critere : aucune interference entre pieces sur toute la levee (61 poses), jeu mini entre pieces voisines."""
import json, itertools, time, numpy as np, trimesh, manifold3d as mf
import meshes as M

SKIP = {('pignon', 'palonnier'), ('palonnier', 'servo_MG996R'), ('joue', 'bague_pignon'), ('pignon', 'bague_pignon'), ('coxa', 'servo_MG996R'), ('pointe', 'tarse'), ('tarse', 'vis_pied'), ('coxa', 'oeil'),
        ('axe_hanche_D8', 'femur'), ('axe_hanche_D8', 'bagues_hanche'), ('bagues_hanche', 'coxa'), ('bagues_hanche', 'rotor'),
        ('bride_servo', 'vis_bride'), ('coxa', 'vis_bride'), ('vis_A', 'coulisseau'), ('galets_PLA', 'vis_galets'), ('joue', 'vis_galets')}
import yoon_v21_cad as _Y
for _k in _Y.NUT_JOINTS:                  # V2.4 : vis dans son ecrou (filetage) ; les vis passent librement dans les pieces
    SKIP.add((f'ecr_{_k}', f'vis_{_k}'))


def man(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, dtype=np.float32), tri_verts=np.asarray(m.faces, dtype=np.uint32)))


def run(poses=range(0, 61)):
    t0 = time.time()
    sh = M.shapes()
    me = {k: M.to_mesh(v) for k, v in sh.items()}
    names = list(me)
    res = {}
    for i in poses:
        mm = {k: man(me[k].copy().apply_transform(M.T(k, i))) for k in names}
        bb = {k: mm[k].bounding_box() for k in names}
        for a, b in itertools.combinations(names, 2):
            if (a, b) in SKIP or (b, a) in SKIP:
                continue
            A, B = bb[a], bb[b]
            if any(A[j] > B[j + 3] or B[j] > A[j + 3] for j in range(3)):
                continue
            v = (mm[a] ^ mm[b]).volume()
            if v > 0.05:
                key = f'{a} / {b}'
                res.setdefault(key, []).append((i, round(v, 2)))
    print('temps', round(time.time() - t0, 1), 's')
    return res


if __name__ == '__main__':
    r = run()
    for k, v in sorted(r.items(), key=lambda kv: -max(x[1] for x in kv[1])):
        print(k, 'poses', [x[0] for x in v][:8], 'max', max(x[1] for x in v), 'mm3')
    json.dump(r, open('verif_collisions.json', 'w'), indent=1)
