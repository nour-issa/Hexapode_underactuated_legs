"""Rendus PNG (matplotlib) de l'assemblage dans une pose donnee."""
import sys, math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import meshes as M, export_v24 as E


def render(i, path, views=((20, -60), (0, -90), (90, -90)), only=None, size=(16, 6)):
    sh = M.shapes()
    fig = plt.figure(figsize=size, dpi=110)
    light = np.array([0.4, -0.6, 0.7]); light /= np.linalg.norm(light)
    data = []
    for k, s in sh.items():
        if only and k not in only:
            continue
        m = M.to_mesh(s, 0.15, 0.3).apply_transform(M.T(k, i))
        col = np.array(E.col(k))
        data.append((m, col))
    for j, (el, az) in enumerate(views):
        ax = fig.add_subplot(1, len(views), j + 1, projection='3d')
        allv = np.vstack([m.vertices for m, _ in data])
        for m, col in data:
            tri = m.vertices[m.faces]
            sh_ = np.clip(np.abs(m.face_normals @ light), 0.25, 1.0)
            fc = np.clip(col[None, :] * (0.45 + 0.55 * sh_[:, None]), 0, 1)
            pc = Poly3DCollection(tri, facecolors=fc, edgecolors='none', linewidths=0)
            ax.add_collection3d(pc)
        c = (allv.max(0) + allv.min(0)) / 2
        r = (allv.max(0) - allv.min(0)).max() / 2
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(el, az); ax.set_axis_off()
    plt.subplots_adjust(0, 0, 1, 1, 0, 0)
    plt.savefig(path)
    plt.close(fig)


if __name__ == '__main__':
    i = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    render(i, sys.argv[2] if len(sys.argv) > 2 else f'/tmp/claude-0/cad/r{i}.png')
