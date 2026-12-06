"""Baie homelab modulaire empilable - generateur de pieces.
Lancer :  python baie.py      -> cree les fichiers STL dans stl/
Toutes les pieces partagent la meme empreinte (LARGEUR x PROFONDEUR) et
s'empilent grace a des tenons aux 4 coins. 1 unite (U) = PAS mm de haut."""
import os
from manifold3d import Manifold
import trimesh

# ---------------- Parametres communs (mm) ----------------
LARGEUR    = 216.0   # largeur exterieure (axe X)
PROFONDEUR = 200.0   # profondeur exterieure (axe Y, avant = Y negatif)
PAS        = 50.0    # hauteur d'une unite (1U)
POTEAU     = 14.0    # section des poteaux d'angle
EP_FOND    = 3.0     # epaisseur du plateau de chaque module
EP_PAROI   = 2.5     # epaisseur des flancs
EP_FACADE  = 3.0     # epaisseur des facades
TENON_D, TENON_H = 6.0, 4.0     # tenons d'empilage (dessus des poteaux)
TROU_TENON_D, TROU_TENON_H = 6.5, 5.0
AVANT_TROU = 2.5     # avant-trou pour vis a plastique 3 mm
PASSAGE    = 3.4     # trou de passage pour vis 3 mm
MARGE_VIS  = 12.0    # distance des vis au haut / bas d'un module
PATIN_D, PATIN_P = 10.5, 1.0

W, D = LARGEUR, PROFONDEUR
PX, PY = W / 2 - POTEAU / 2, D / 2 - POTEAU / 2   # centres des poteaux
COINS = [(sx * PX, sy * PY) for sx in (-1, 1) for sy in (-1, 1)]

def boite(x0, y0, z0, x1, y1, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))

def cyl(d, h, x=0, y=0, z=0):
    return Manifold.cylinder(h, d / 2, d / 2, 40).translate((x, y, z))

def cyl_y(d, h, x, y, z):   # cylindre oriente selon Y (trous en facade/arriere)
    return Manifold.cylinder(h, d / 2, d / 2, 32).rotate((90, 0, 0)).translate((x, y + h / 2, z))

def fentes_plateau(z0, ep, bord=22, larg=8, ecart=14):
    """Fentes d'aeration dans un plateau."""
    m = Manifold()
    x = -W / 2 + bord
    while x + larg <= W / 2 - bord:
        m += boite(x, -D / 2 + bord, z0 - 1, x + larg, D / 2 - bord, z0 + ep + 1)
        x += ecart
    return m

def module(n_u=1):
    """Module de n_u unites : plateau + 4 poteaux + 2 flancs aeres. Avant et arriere ouverts."""
    H = n_u * PAS
    m = boite(-W / 2, -D / 2, 0, W / 2, D / 2, EP_FOND) - fentes_plateau(0, EP_FOND)
    for x, y in COINS:
        m += boite(x - POTEAU / 2, y - POTEAU / 2, 0, x + POTEAU / 2, y + POTEAU / 2, H)
        m += cyl(TENON_D, TENON_H, x, y, H)                       # tenon
        m -= cyl(TROU_TENON_D, TROU_TENON_H, x, y, -0.01)          # logement de tenon
        for z in (MARGE_VIS, H - MARGE_VIS):                     # avant-trous facade / eclisses
            yf = -D / 2 if y < 0 else D / 2
            m -= cyl_y(AVANT_TROU, 24, x, yf, z)
    for sx in (-1, 1):                                           # flancs avec fentes verticales
        x0 = sx * (W / 2) - (EP_PAROI if sx > 0 else 0)
        flanc = boite(x0, -D / 2 + POTEAU, 0, x0 + EP_PAROI, D / 2 - POTEAU, H)
        y = -D / 2 + POTEAU + 10
        while y + 6 <= D / 2 - POTEAU - 10:
            flanc -= boite(x0 - 1, y, EP_FOND + 8, x0 + EP_PAROI + 1, y + 6, H - 8)
            y += 12
        m += flanc
    return m

def socle():
    """Socle : pose sur le meuble, patins dessous, tenons dessus."""
    ep = 6.0
    m = boite(-W / 2, -D / 2, 0, W / 2, D / 2, ep) - fentes_plateau(0, ep, bord=30)
    for x, y in COINS:
        m += cyl(TENON_D, TENON_H, x, y, ep)
        m -= cyl(PATIN_D, PATIN_P * 2, x, y, -PATIN_P)
    return m

def capot():
    """Capot du haut (exporte a l'envers, pret a imprimer : logements de tenons vers le haut)."""
    ep, h_plot = 4.0, 6.0
    m = boite(-W / 2, -D / 2, 0, W / 2, D / 2, ep) - fentes_plateau(0, ep, bord=30)
    for x, y in COINS:
        m += boite(x - POTEAU / 2, y - POTEAU / 2, ep, x + POTEAU / 2, y + POTEAU / 2, ep + h_plot)
        m -= cyl(TROU_TENON_D, TROU_TENON_H + 0.01, x, y, ep + h_plot - TROU_TENON_H)
    return m

def facade_base(n_u):
    """Plaque de facade a plat (X = largeur, Y = hauteur), avec 4 trous de fixation."""
    H = n_u * PAS
    m = boite(-W / 2, 0, 0, W / 2, H, EP_FACADE)
    for sx in (-1, 1):
        for z in (MARGE_VIS, H - MARGE_VIS):
            m -= cyl(PASSAGE, EP_FACADE + 2, sx * PX, z, -1)
    return m

def facade_ouverte(n_u=1, larg=178, bas=EP_FOND + 1, haut_marge=6):
    """Facade avec grande ouverture (ex. EliteDesk : boutons, ports USB et entree d'air)."""
    H = n_u * PAS
    return facade_base(n_u) - boite(-larg / 2, bas, -1, larg / 2, H - haut_marge, EP_FACADE + 1)

def facade_aeree(n_u=1):
    """Facade pleine avec fentes verticales d'aeration."""
    H, m = n_u * PAS, facade_base(n_u)
    x = -W / 2 + 26
    while x + 5 <= W / 2 - 26:
        m -= boite(x, 9, -1, x + 5, H - 9, EP_FACADE + 1)
        x += 10
    return m

def eclisse():
    """Plaquette arriere qui relie deux modules empiles (2 vis)."""
    m = boite(-POTEAU / 2, 0, 0, POTEAU / 2, 2 * MARGE_VIS + 16, EP_FACADE)
    for z in (8, 8 + 2 * MARGE_VIS):
        m -= cyl(PASSAGE, EP_FACADE + 2, 0, z, -1)
    return m

PIECES = {
    "socle": socle(),
    "capot": capot(),
    "module_1U": module(1),
    "module_2U": module(2),
    "facade_elitedesk_1U": facade_ouverte(1),
    "facade_aeree_1U": facade_aeree(1),
    "facade_aeree_2U": facade_aeree(2),
    "eclisse": eclisse(),
}

if __name__ == "__main__":
    os.makedirs("stl", exist_ok=True)
    for nom, p in PIECES.items():
        mm = p.to_mesh()
        t = trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts)
        t.export(f"stl/{nom}.stl")
        print(f"{nom:22s} etanche={t.is_watertight}  dim={t.extents.round(1)}  vol={t.volume/1000:.0f} cm3")
