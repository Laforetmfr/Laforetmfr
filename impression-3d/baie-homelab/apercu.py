"""Rend un apercu de la baie assemblee (6U) -> apercu_baie.png"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from baie import *

def tri(m):
    mm = m.to_mesh(); v = mm.vert_properties[:, :3]; return v[mm.tri_verts]

def fac(m, z0): return m.rotate((90, 0, 0)).translate((0, -D / 2, z0))

z = 6.0
pieces = [(socle(), "#3a3f47")]
pile = [(1, facade_ouverte(1)), (1, facade_aeree(1)), (2, facade_aeree(2)), (2, facade_aeree(2))]
for n, f in pile:
    pieces += [(module(n).translate((0, 0, z)), "#3a3f47"), (fac(f, z), "#e07b39")]
    z += n * PAS
pieces.append((capot().rotate((180, 0, 0)).translate((0, 0, z + 10)), "#3a3f47"))
pc = boite(-88.5, -D / 2 + 4, 6 + EP_FOND, 88.5, -D / 2 + 179, 6 + EP_FOND + 34)   # EliteDesk
pieces.insert(0, (pc, "#9aa3ad"))

fig = plt.figure(figsize=(8, 9)); ax = fig.add_subplot(projection="3d")
for m, c in pieces:
    ax.add_collection3d(Poly3DCollection(tri(m), facecolor=c, edgecolor="none", alpha=1))
ax.set_xlim(-170, 170); ax.set_ylim(-170, 170); ax.set_zlim(0, 330)
ax.set_box_aspect((1, 1, 0.97)); ax.view_init(18, -60); ax.axis("off")
ax.computed_zorder = False
plt.savefig("apercu_baie.png", dpi=110, bbox_inches="tight")
