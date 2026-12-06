"""Support vertical pour HP EliteDesk 800 G4 Mini (177 x 175 x 34 mm).
Modifier les parametres puis lancer :  python support_elitedesk.py
Genere support_elitedesk.stl"""
from manifold3d import CrossSection, Manifold
import trimesh

# ---- Parametres (mm) ----
EPAISSEUR_PC = 34.0   # epaisseur du mini PC
JEU          = 1.5    # jeu pour que le PC rentre facilement
LONGUEUR     = 120.0  # longueur du support (le PC fait 175 mm de profondeur)
LARGEUR_BASE = 90.0   # largeur au sol (stabilite)
EP_BASE      = 4.0    # epaisseur du fond
EP_PAROI     = 5.0    # epaisseur des parois
H_PAROI      = 45.0   # hauteur des parois depuis le sol
CHANFREIN    = 2.0    # chanfrein d'entree en haut des parois
PATIN_D      = 10.5   # diametre des logements de patins (0 = aucun)
PATIN_P      = 1.0    # profondeur des logements de patins

s = (EPAISSEUR_PC + JEU) / 2           # demi-largeur de la fente
w = s + EP_PAROI                       # demi-largeur exterieure des parois
b = LARGEUR_BASE / 2

# Profil (x = largeur, y = hauteur), avec parois en pente vers la base
cote_droit = [(b, 0), (b, 3), (w + 8, 14), (w, 24), (w, H_PAROI),
              (s + CHANFREIN, H_PAROI), (s, H_PAROI - CHANFREIN), (s, EP_BASE)]
gauche = [(-x, y) for (x, y) in reversed(cote_droit)]
profil = cote_droit + gauche

corps = (CrossSection([profil]).extrude(LONGUEUR)
         .rotate((90, 0, 0)).translate((0, LONGUEUR / 2, 0)))

# Fenetres dans les parois (economie de matiere + aeration)
fen_l, fen_h = LONGUEUR - 40, H_PAROI - 26
fenetre = Manifold.cube((2 * w + 30, fen_l, fen_h)).translate((-(w + 15), -fen_l / 2, 18))
# Ouverture dans le fond
fond = Manifold.cube((2 * s - 12, LONGUEUR - 40, 20)).translate((-(s - 6), -(LONGUEUR - 40) / 2, -5))
corps = corps - fenetre - fond

# Logements pour patins antiderapants (dessous)
if PATIN_D > 0:
    for x in (-b + 9, b - 9):
        for y in (-LONGUEUR / 2 + 10, LONGUEUR / 2 - 10):
            corps = corps - Manifold.cylinder(PATIN_P * 2, PATIN_D / 2, PATIN_D / 2, 48).translate((x, y, -PATIN_P))

m = corps.to_mesh()
mesh = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts)
mesh.export("support_elitedesk.stl")
print("etanche:", mesh.is_watertight, "| dimensions:", mesh.extents.round(1),
      "| volume cm3:", round(mesh.volume / 1000, 1))
