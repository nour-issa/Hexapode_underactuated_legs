"""Patte Yoon-Choi V2.1 de l'hexapode : source parametrique CadQuery (mm, N, degres).

Cinematique : source_cinematique/v21_E0.15_s1_frames.json (61 poses, coulisseau x = 0 -> 15 mm,
pose 0 = patte levee, pose 60 = pied au sol). Coordonnees 2D (u, v) dans le plan de la patte,
origine sur l'axe de hanche B, u vers l'exterieur, v vers le haut.

REPERE 3D (comme la patte 4C) : origine sur l'axe de lacet a la hauteur de la « racine »,
x vers l'exterieur, z vers le haut, y = z ^ x. Patte DROITE de reference, GAUCHE = miroir (plan xz).
Hanche B en (HX, 0, HZ) ; un point (u, v) du plan de patte est en x = HX + u, z = HZ + v.

PLANS (y) : 5 plans de biellettes (0 a 4), puis le plan du coulisseau / pignon, puis la joue exterieure.
  plan 0 : bielle du tarse (cb, a ressort)
  plan 1 : bielle du tibia (c2), relais du genou, tarse
  plan 2 : rotor de hanche, tibia
  plan 3 : femur, bielle d'entree du rotor (cA2)
  plan 4 : bielle d'entree du femur (cA1), bielle du relais (ca)
  plan 5 : coulisseau + cremaillere + pignon ; chariot MGN7 entre le coulisseau et la joue
Le servo MG996R est couche au-dessus de la racine du femur, arbre selon +y, corps vers l'exterieur.
"""
import json, math, os
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
_F = json.load(open(os.path.join(HERE, 'source_cinematique', 'v21_E0.15_s1_frames.json')))
KEYS = _F['keys']
FRAMES = [{k: (r[2 * i], r[2 * i + 1]) for i, k in enumerate(KEYS)} for r in _F['n']]
for f in FRAMES:
    f['B'] = (0.0, 0.0)
NPOSE = len(FRAMES)
ST = NPOSE - 1          # pose au sol
UP = 0                  # pose levee
S_STROKE = _F['S']      # 15 mm
d2r = math.radians

# ============================== PARAMETRES ==============================
HX, HZ = 54.0, -10.0            # hanche dans le repere racine                         [a valider : chassis]
SLOT_T, SLOT_GAP = 6.0, 0.5     # epaisseur d'un plan, jeu entre plans (rondelle 0,5)
Y_S0 = -9.5                     # debut du plan 0 (le tarse, plan 1, est centre sur y = 0)


def slot(k):
    y0 = Y_S0 + k * (SLOT_T + SLOT_GAP)
    return (y0, y0 + SLOT_T)


Y_SL = (slot(4)[1] + SLOT_GAP, slot(4)[1] + SLOT_GAP + 6.0)    # plaque du coulisseau 23 .. 29
RACK_B, RACK_H, RACK_HP = 10.0, 10.0, 9.0   # cremaillere acier m1 10 x 10 (largeur y, hauteur, dos -> ligne primitive)
Y_RACK = (Y_SL[0], Y_SL[0] + RACK_B)         # 23 .. 33
MGN_H, MGN_W, MGN_L, MGN_RW, MGN_RH = 10.0, 20.0, 28.9, 9.0, 6.5   # MGN9C (rail 9 x 6.5) : MR ~12 N.m
Y_CAR = (Y_SL[1], Y_SL[1] + MGN_H)           # (V2.3, plus utilise)
T_JOUE = 6.0
# V2.4 : rail MGN9 + chariot SUPPRIMES -> glissiere en queue d'aronde imprimee : languette sur la joue, rainure dans le
# coulisseau, ruban PTFE adhesif sur les flancs. La joue se rapproche de 3,5 mm (37 -> 33,5).
Y_JOUE = (Y_RACK[1] + 0.5, Y_RACK[1] + 0.5 + T_JOUE)   # 33,5 .. 39,5 (rondelle PTFE 0,5 entre pignon et joue)
QA = dict(y_tete=29.6, l_tete=11.0, l_pied=8.0, jeu=0.4, n_mur=10.0)   # queue d'aronde : y de la tete, largeurs tete / pied, decalage du profil (jeu ~0,23 mm normal aux flancs)
Y_COUL = (Y_SL[0], Y_JOUE[0] - 0.3)                    # coulisseau 23 .. 33,2
# V2.4b (Abdess : PLA sur PLA ne glisse pas) : queue d'aronde REMPLACEE par 4 GALETS 623ZZ (3 x 10 x 4) sur vis M3 x 10
# ISO 7380 fixees dans la joue (ecrou prisonnier cote exterieur). Le coulisseau porte une NERVURE n -8 .. -2, y 29 .. 33,2 ;
# 2 galets roulent sur sa face -n, 2 sur sa face +n (trous OBLONGS +-0,6 dans la joue : reglage du jeu a zero).
# Les galets sont hors du passage de l'axe A (tete de vis et ecrou A). Butees : les bouts du coulisseau viennent contre
# les bords de la fenetre du toit de la coxa, 1,5 mm apres la course normale.
NERV = (-8.0, -2.0)                                     # nervure (n)
Y_PL1 = Y_SL[1]                                         # dessus de la plaque 29
COUL_T = (-30.0, 28.0)                                  # coulisseau le long du rail (relatif a A, pose au sol)
GAL = dict(r=5.0, w=4.0, y0=29.2, t=(-25.0, 8.0), n=(NERV[0] - 5.05, NERV[1] + 5.05), reglage=0.6)
VIS_GAL = dict(rh=2.85, kh=1.65, L=10.0)                # M3 x 10 ISO 7380 (tete bombee D5,7 x 1,65)
SURCOURSE = 1.5
Y_IN = (slot(0)[0] - SLOT_GAP - 8.0, slot(0)[0] - SLOT_GAP)   # flasque interieure -18 .. -10 (porte l'axe de hanche en porte-a-faux)
Y_HUB = (Y_IN[0], slot(0)[1])                                   # moyeu de hanche : -18 .. -3.5 (le plan 0 est libre autour de B)

# pignon / cremaillere
# V2.3 : pignon + cremaillere EN PLA (avant : acier m1 Z12). En m1 la dent PLA voyait ~30 MPa en marche / ~67 MPa au blocage
# (Lewis, b = 10). Passage en m1,5 Z14 (R 10,5) : ~10 MPa en marche, ~22 MPa au blocage. L'axe du pignon (servo, accouplement,
# roulement) NE BOUGE PAS (N_PIN = 24) : c'est la ligne primitive de la cremaillere qui descend (18 -> 13,5). La cremaillere est
# maintenant venue de matiere avec le coulisseau (dents imprimees a plat, dans le plan des couches).
M_GEAR, Z_PIN = 1.5, 14
R_PIN = M_GEAR * Z_PIN / 2      # 10.5 -> 15 mm = 82 deg de servo
N_PIN = 24.0                    # axe du pignon (inchange)
N_PITCH = N_PIN - R_PIN         # 13.5 : ligne primitive de la cremaillere
N_ROOT = N_PITCH - 1.25 * M_GEAR    # 11.625 : pied des dents
N_TIP = N_PITCH + M_GEAR            # 15.0 : tete des dents
N_RACK_BACK = 10.5              # bord du coulisseau cote chariot (le chariot MGN9C s'arrete a n = 10)
JEU_FLANC = 0.12                # jeu d'impression par flanc (dents amincies)
PA = math.radians(20.0)
T_PIN = -15.0                   # position du pignon le long du rail par rapport a A a mi-course (<0 = au-dessus)
RACK_T = (-29.0, -1.0)          # cremaillere le long du rail, relatif a A (longueur 28)

# servo MG996R couche (arbre +y), corps vers +u
SERVO_W, SERVO_L, SERVO_H_CASE = 19.7, 40.7, 36.5
SERVO_H_TAB = (28.0, 30.5)
SERVO_TAB_SPAN, SERVO_HOLES = 54.0, (48.0, 10.0)
SERVO_SHAFT_OFF = 10.35
Y_SERVO_TOP = 7.5               # dessus du boitier (cote arbre)
Y_SERVO_BOT = Y_SERVO_TOP - SERVO_H_CASE     # -29
Y_TAB = (Y_SERVO_BOT + SERVO_H_TAB[0], Y_SERVO_BOT + SERVO_H_TAB[1])   # -1 .. 1.5
COUPLER = (Y_SERVO_TOP + 2.0, Y_RACK[0] - 0.5, 7.0)   # (V2.3)
# V2.4 : pignon tout PLA monte DIRECTEMENT sur le palonnier en croix du servo (fourni avec le MG996R, bras recoupes a D14) :
# fut R8 avec empreinte en croix cote servo, tourillon D8 cote joue dans une douille laiton 10 x 1 (remplace arbre + accouplement + 625)
FUT = dict(y0=Y_SERVO_TOP + 2.3, r=8.0, croix_l=5.8, croix_r=7.2, croix_h=2.6, moyeu_r=5.2, moyeu_h=6.0)
TOUR = dict(r=4.0, y1=Y_JOUE[1] - 0.3)
SHAFT_D = 5.0
BRG = (16.0, 5.0)               # 625ZZ dans la joue

# axes et douilles (perage = diametre exterieur de la douille + 0.1)
PIN_B = 8.0                     # axe de hanche D8, tourne dans une douille laiton D10 de la coxa
# V2.4 : l'axe acier est remplace par une VIS M8 x 35 ISO 4017 (tete hexagonale) posee depuis l'interieur : tete contre le
# moyeu de la coxa (rondelle PTFE M8 1 mm), vissee dans le femur (avant-trou D7, frein filet) et affleurant sa face exterieure
# (cote exterieur encombre par les bielles cA1 / ca). Bague d'arret et vis M3 supprimees.
HIP_BOLT = dict(L=35.0, k=5.3, s=13.0, ron=1.0)
SLV_B = 11.0                    # V2.4e : BAGUES PLA imprimees D11 / D8,3 (coxa, rotor, joue) a la place des tubes laiton 10 x 1
R_BAGUE_I = 4.15                # alesage des bagues PLA (vis M8 et tourillon D8 du pignon, jeu radial 0,15)
SLV4, SLV3 = 5.0, 4.0           # douilles laiton D5 x 0.45 (M4) et D4 x 0.45 (M3)
PINS = {'A': 4, 'C1': 4, 'D': 4, 'G': 4, 'C2': 3, 'P2': 3, 'P3': 3, 'Q2': 3, 'Q3': 3, 'Q4': 3, 'Q5': 3}

# largeurs (identiques au tri des plans : lay.py)
HW_BONE, R_BONE = 6.0, 7.0
HW_ARM, R_ARM = 4.0, 5.0
HW_CPL, R_CPL = 3.5, 4.5
R_CPL4 = 5.5                    # yeux des bielles sur axes M4

# poteau de la joue (zone libre trouvee par balayage : free.py)
POST = (7.0, -21.0)
R_POST = 4.0

# pied : pointe coulissante + micro-switch D2F (reprise de la 4C)
R_BALL, D_PLUNGER, D_BORE, COURSE, L_GUIDE = 6.0, 4.8, 5.4, 1.5, 24.0
# V2.4d (Abdess) : tige D4,8 sur toute sa longueur (plus de col) -> le ressort 0,6 x 7 x 10 (Di 5,8) s'enfile par le
# haut de la tige avant de la glisser dans le tarse : pointe d'une seule piece. Alesage 5,4 (jeu radial 0,3) : appui du ressort en haut = couronne 5,4..7,4 au fond du lamage (fil 5,8..7,0 entierement porte), en bas = epaulement de la bille D12.
# V2.4 (Abdess) : alesage 8,2 -> 8,4 (jeu radial 0,3, impression PLA) ; tete de la pointe RALLONGEE : l'epaulement de la
# bille reste a GARDE_TETE du tarse meme pointe enfoncee (avant il venait buter contre le bout du tarse) ; ressort de
# rappel de compression autour de la tige, entre une lamage au bout du tarse et l'epaulement de la bille.
GARDE_TETE = 4.0                # jeu mini epaulement / tarse, pointe enfoncee
LAMAGE_RP = (7.4, 2.5)          # logement du ressort au bout du tarse : D, profondeur (V2.4b : ressort de la boite d'Abdess)
RESSORT_PIED = dict(De=7.0, d=0.6, L0=10.0, n=6)    # V2.4b : 0,6 x 7 x 10, 6 spires (boite inox 304 d'Abdess), ~1,1 N/mm
D_COU = 5.2                     # V2.4b : col de la pointe sous le tarse (le ressort Di 5,8 passe autour)
SW = (12.8, 6.5, 5.8)

# ressort de la bielle du tarse (cheville souple, precharge 60 N)
CB_TUBE = (12.0, 9.0)           # tube : D ext, D int (V2.4 : 8,4 -> 9,0, ressort De 8 libre)
CB_ROD = 8.2                    # V2.4 : jeu radial 0,4 dans le tube (impression PLA)
CB_STOP = 35.0                  # V2.4 : vis de butee a 35 mm du debut du tube (avant 30)
CB_SPIGOT = (4.6, 3.0)          # V2.4 : tetons de centrage du ressort (D, longueur) au fond du tube et au bout de la tige
CB_Y = -9.6                     # axe du tube (le tube deborde du plan 0 vers -y, rien ne passe la)
SPRING = dict(De=8.0, d=1.4, L0=28.0, k=16.0, pre=60.0)
# V2.2 : course de securite 5 -> 9 mm (ressort a 15,25 mm, spires jointives ~14 mm : 1,25 de marge ; 204 N en butee)
CB_TRAVEL = 9.0   # fil 1,4, ~8 spires utiles ; rigide jusqu'a 60 N (marche : 54 N)

# ============================== OUTILS ==============================
def P(i, k):
    return FRAMES[i][k]


def uv2x(p):
    return (HX + p[0], HZ + p[1])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def mul(a, s):
    return (a[0] * s, a[1] * s)


def norm(a):
    return math.hypot(a[0], a[1])


def unit(a):
    n = norm(a)
    return (a[0] / n, a[1] / n)


AL = json.load(open(os.path.join(HERE, 'source_cinematique', 'v21_E0.15_s1.json')))['q1'][2]
DV = (math.cos(AL), math.sin(AL))        # direction du rail (sens de la course, vers le bas)
NV = (-DV[1], DV[0])   # normale
if NV[0] < 0:
    NV = (-NV[0], -NV[1])                 # normale vers l'exterieur (+u)
A_MID = mul(add(P(UP, 'A'), P(ST, 'A')), 0.5)


def rail_pt(n, t, a=None):
    """Point du coulisseau : n perpendiculaire au rail (vers +u), t le long du rail, relatif a A (pose au sol)."""
    a = P(ST, 'A') if a is None else a
    return add(a, add(mul(NV, n), mul(DV, t)))


PIN_UV = add(A_MID, add(mul(NV, N_PIN), mul(DV, T_PIN)))      # axe du pignon (fixe)
SC_U = PIN_UV[0] + SERVO_SHAFT_OFF                          # centre du boitier (u)
SERVO_BOX = (PIN_UV[0] + SERVO_SHAFT_OFF - SERVO_L / 2, PIN_UV[0] + SERVO_SHAFT_OFF + SERVO_L / 2,
             PIN_UV[1] - SERVO_W / 2, PIN_UV[1] + SERVO_W / 2)   # u0, u1, v0, v1


from shapely.geometry import Point, LineString, Polygon, MultiPolygon, box as _sbox
from shapely.ops import unary_union


def box2(u0, u1, v0, v1):
    return _sbox(u0, v0, u1, v1)


def windows(outline_uv, keep, y0, y1, wall=5.0, rmin=4.0):
    """Fenetres d'allegement : contour retreci de `wall` moins les zones a garder, coins arrondis (r >= rmin)."""
    w = Polygon(outline_uv).buffer(-wall).difference(unary_union([k.buffer(wall * 0.5) for k in keep]))
    w = w.buffer(-rmin).buffer(rmin)
    geoms = list(w.geoms) if isinstance(w, MultiPolygon) else ([w] if not w.is_empty else [])
    out = None
    for g in geoms:
        if g.area < 40:
            continue
        sl = slab(list(g.exterior.coords)[:-1], y0, y1)
        out = sl if out is None else out.union(sl)
    return out if out is not None else cq.Workplane().box(0.01, 0.01, 0.01).translate((0, -1000, 0))


def disk(c, r, n=40):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def hull(pts):
    pts = sorted(set((round(p[0], 4), round(p[1], 4)) for p in pts))
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def slab(pts_uv, y0, y1):
    """Polygone (u, v) du plan de patte extrude de y0 a y1 (repere racine)."""
    pts = [uv2x(p) for p in pts_uv]
    s = cq.Workplane('XZ').polyline(pts).close().extrude(-(y1 - y0))
    return s.translate((0, y0, 0))


def link(pa, pb, hw, ra, rb, y0, y1):
    """Barre : enveloppe de 2 disques + bande de demi-largeur hw."""
    return slab(hull(disk(pa, ra) + disk(pb, rb)), y0, y1) if hw >= min(ra, rb) else \
        slab(hull(disk(pa, ra) + disk(pb, rb)), y0, y1)


def bar(pa, pb, hw, ra, rb, y0, y1):
    d = unit(sub(pb, pa))
    n = (-d[1], d[0])
    band = [add(pa, mul(n, hw)), add(pb, mul(n, hw)), add(pb, mul(n, -hw)), add(pa, mul(n, -hw))]
    s = slab(band, y0, y1)
    s = s.union(cyl_y(ra, y0, y1, pa)).union(cyl_y(rb, y0, y1, pb))
    return s


def cyl_y(r, y0, y1, c_uv):
    x, z = uv2x(c_uv)
    return cq.Workplane('XZ', origin=(x, 0, z)).circle(r).extrude(-(y1 - y0)).translate((0, y0, 0))


def hole(r, c_uv, y0=-80, y1=80):
    return cyl_y(r, y0, y1, c_uv)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def box_uv(u0, u1, y0, y1, v0, v1):
    x0, z0 = uv2x((u0, v0))
    x1, z1 = uv2x((u1, v1))
    return box(x0, x1, y0, y1, z0, z1)


def cyl_z(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane('XY', origin=(x, y, z0)).circle(r).extrude(z1 - z0)


# V2.2 : la piece « ancre » de chaque articulation recoit le trou de fixation de la vis (avant-trou M3 a tarauder
# Ø2,5, ou logement d'insert laiton M4 court Ø5,6), les autres pieces le percage de la douille. En V2.1 toutes les
# pieces avaient le percage de douille (Ø4,1 / Ø5,1) : les vis n'auraient pas pu se visser.
ANCHOR = {'A': 'coulisseau', 'C1': 'femur', 'C2': 'rotor', 'P2': 'rotor', 'P3': 'rotor', 'Q2': 'tibia',
          'Q3': 'relais', 'D': 'relais', 'G': 'tarse', 'Q4': 'relais', 'Q5': 'tarse'}
R_TAP3, R_INS4, L_INS4, R_SCR4 = 1.6, 2.8, 4.5, 2.2     # V2.4 : M3 en passage D3,2 + ecrou prisonnier (plus de filetage dans le PLA)


def bore(k, body=None):
    """Rayon de percage pour l'axe au point k (douille laiton) ; avant-trou si `body` est l'ancre de k."""
    if body is not None and ANCHOR.get(k) == body:
        return R_TAP3 if PINS[k] == 3 else R_SCR4
    if k in EPAUL:
        return EPAUL_D / 2 + 0.15   # V2.4e : vis a epaulement D5 (A, C1, D : les plus chargees)
    return PINS[k] / 2 + 0.15       # V2.4e : plus de douilles laiton, la vis tourne directement dans le PLA (jeu radial 0,15)


def anchor_cut(sh, k, body):
    """Trou d'ancre complet : avant-trou + logement d'insert M4 (cote tete, profondeur 4,5) si M4."""
    sh = sh.cut(hole(bore(k, body), S[k]))
    if PINS[k] == 3:
        sh = sh.cut(poche_ecrou(k))                   # V2.4 : ecrou M3 prisonnier cote bout de vis
    if PINS[k] == 4 and body != 'coulisseau':
        # V2.4 (Abdess : pas d'inserts a acheter) : ECROU M4 PRISONNIER (ISO 4032, 7 sur plats x 3,2) dans une poche
        # hexagonale 7,15 x 3,4 sur la face cote BOUT de vis, a la place de l'insert laiton cote tete
        sh = sh.cut(poche_ecrou(k))
    return sh


ECROU4 = (7.15, 3.4)        # poche : sur plats, profondeur
ECROU3 = (5.65, 2.6)        # V2.4 : ecrou M3 ISO 4032 (5,5 x 2,4)
NUT_JOINTS = ('C1', 'D', 'G', 'C2', 'P2', 'P3', 'Q2', 'Q3', 'Q4', 'Q5')


def _hexa(c, af, y0, y1):
    rc = af / math.sqrt(3)
    return slab([add(c, (rc * math.cos(math.pi / 3 * i), rc * math.sin(math.pi / 3 * i))) for i in range(6)], y0, y1)


def _retrait_ecrou(k):
    """V2.4 : retrait de l'ecrou sous la face = ce qui manque a la vis pour affleurer (0 ou 0,5) + 0,1 : l'ecrou est
    enfonce pour que la vis traverse TOUT l'ecrou (engagement complet)."""
    d, yf, sd, _, _ = JOINTS[k]
    y0, y1 = ANCHOR_SLOT[k]
    far = y0 if sd > 0 else y1
    yh, tip = vis_geom(k)
    return far, sd, max(0.0, (tip - far) * sd) + 0.1


def poche_ecrou(k, af=None, h=None):
    d = PINS[k]
    af = af or (ECROU4[0] if d == 4 else ECROU3[0])
    hn = 3.2 if d == 4 else 2.4
    far, sd, r = _retrait_ecrou(k)
    depth = r + hn + 0.2
    return _hexa(S[k], af, min(far - sd, far + sd * depth), max(far - sd, far + sd * depth))


def ecrou(k):
    """Ecrou ISO 4032 dans sa poche (M4 : 7 x 3,2 ; M3 : 5,5 x 2,4), enfonce pour un engagement complet de la vis."""
    d = PINS[k]
    af, h = (7.0, 3.2) if d == 4 else (5.5, 2.4)
    far, sd, r = _retrait_ecrou(k)
    a, b = far + sd * r, far + sd * (r + h)
    return _hexa(S[k], af, min(a, b), max(a, b)).cut(hole(d / 2 - 0.1, S[k]))


def eye(k):
    return R_CPL4 if PINS[k] == 4 else R_CPL


# ============================== CORPS MOBILES (modelises en pose au sol) ==============================
S = FRAMES[ST]
SL = {n: slot(n) for n in range(5)}


def femur():
    y0, y1 = SL[3]
    f = bar(S['B'], S['D'], HW_BONE, 8.0, R_BONE, y0, y1)
    f = f.union(bar(S['B'], S['C1'], HW_ARM + 1, 8.0, R_CPL4 + 0.5, y0, y1))
    for k, r in (('B', 3.5), ('D', bore('D'))):            # V2.4 : B = avant-trou D7 de la vis M8 (taraudee dans le PLA)
        f = f.cut(hole(r, S[k]))
    f = anchor_cut(f, 'C1', 'femur')
    # allegement : fenetre oblongue dans le milieu du femur
    d = unit(sub(S['D'], S['B']))
    a, b = add(S['B'], mul(d, 22)), add(S['B'], mul(d, 72))
    f = f.cut(bar(a, b, 2.2, 2.2, 2.2, y0 - 1, y1 + 1))
    for so in OEIL_FEMUR:
        f = f.union(oeillet(S['B'], S['D'], so, -T_OEIL, y0, y1))
    return f


def rotor():
    y0, y1 = SL[2]
    r = cyl_y(9.0, y0, y1, S['B'])
    for k in ('C2', 'P2', 'P3'):
        r = r.union(bar(S['B'], S[k], HW_ARM, 8.0, R_ARM, y0, y1))
    r = r.cut(hole(SLV_B / 2 + 0.05, S['B']))
    for k in ('C2', 'P2', 'P3'):
        r = anchor_cut(r, k, 'rotor')
    return r


def relais():
    y0, y1 = SL[1]
    r = cyl_y(R_ARM + 1, y0, y1, S['D'])
    for k in ('Q3', 'Q4'):
        r = r.union(bar(S['D'], S[k], HW_ARM, R_ARM + 1, R_ARM, y0, y1))
    for k in ('D', 'Q3', 'Q4'):
        r = anchor_cut(r, k, 'relais')
    return r


# ---------- PASSAGE DES FILS DU SWITCH (V2.1c, 24/11, Abdess : « verifie ... ou faire passer les fils ») ----------
# 2 fils AWG28 silicone (D ~1 mm) : sortie du logement des cosses par une rainure face -y du tarse -> boucle libre au
# genou G -> oeillets sur le flanc du tibia (cote t < 0, dans son plan) -> boucle libre au genou D -> oeillets sous le
# femur -> boucle libre a la hanche -> oeillet sur la flasque interieure de la coxa -> vers le corps.
# Trajet verifie sans collision sur les 61 poses (verif_fils.py) ; variation de longueur des boucles <= 4 mm.
R_OEIL, L_OEIL, T_OEIL = 1.3, 4.0, 8.0
OEIL_TIBIA = (12.0, 29.0, 46.0)          # s depuis D, vers G
OEIL_FEMUR = (18.0, 40.0, 62.0, 86.9)    # s depuis B, vers D
OEIL_COXA = ((15.0, -10.0), -7.0)        # (u, v), y du centre du trou


def oeillet(pa, pb, s, t, y0, y1):
    """Patte a oeillet sur le flanc d'un os (dans son plan) : trou D2,6 le long de l'os, centre a t du milieu."""
    d = unit(sub(pb, pa))
    n = (-d[1], d[0])
    sg = 1 if t > 0 else -1
    t_in, t_out = sg * (HW_BONE - 0.6), t + sg * (R_OEIL + 1.2)
    tm, hw = (t_in + t_out) / 2, abs(t_out - t_in) / 2
    a = add(pa, add(mul(d, s - L_OEIL / 2), mul(n, tm)))
    b = add(pa, add(mul(d, s + L_OEIL / 2), mul(n, tm)))
    lug = bar(a, b, hw, 0.01, 0.01, y0, y1)
    try:                                                   # V2.2 : coins du porte-cable arrondis (etaient vifs)
        lug = lug.edges('|Y').fillet(min(1.2, hw * 0.9))
    except Exception:
        pass
    c = add(pa, add(mul(d, s - L_OEIL), mul(n, t)))
    x, z = uv2x(c)
    tr = cq.Workplane().add(cq.Solid.makeCylinder(R_OEIL, 2 * L_OEIL, cq.Vector(x, (y0 + y1) / 2, z), cq.Vector(d[0], 0, d[1])))
    return lug.cut(tr)


def oeillet_coxa():
    (u, v), yc = OEIL_COXA
    lug = box_uv(u - 2.5, u + 2.5, Y_IN[1] - 0.5, yc + R_OEIL + 1.1, v - 2.6, v + 2.6)
    lug = lug.edges('|X').fillet(1.2)                     # V2.2 : aretes arrondies
    x, z = uv2x((u - 4, v))
    return lug.cut(cq.Workplane().add(cq.Solid.makeCylinder(R_OEIL, 8, cq.Vector(x, yc, z), cq.Vector(1, 0, 0))))


def tibia():
    y0, y1 = SL[2]
    t = bar(S['D'], S['G'], HW_BONE, R_BONE, R_BONE, y0, y1)
    t = t.union(bar(S['D'], S['Q2'], HW_ARM, R_BONE, R_ARM, y0, y1))
    for so in OEIL_TIBIA:
        t = t.union(oeillet(S['D'], S['G'], so, -T_OEIL, y0, y1))
    for k in ('D', 'G'):
        t = t.cut(hole(bore(k), S[k]))
    t = anchor_cut(t, 'Q2', 'tibia')
    return t


def _ax_tarse():
    return unit(sub(S['F'], S['G']))


# ---------- PIED A SWITCH (V2.1b, 24/11, Abdess : « ajoute le systeme de pied sur sol avec switch comme la 4C ») ----------
# Meme principe et memes composants que la 4C : pointe coulissante D7,8 dans alesage D8,2 (guidage 24), bout spherique R6
# dont l'epaulement fait butee, course 1,5 ; micro-switch D2F EN LIGNE au-dessus de la pointe (le poussoir touche le haut
# de la pointe au repos) ; goupille M2 x 16 + ecrou qui retient la pointe par un meplat ; switch tenu par 2 vis M2 x 8.
# Adaptations Yoon : tout est dans le tarse (axe G -> F, 58,1 mm) ; le bloc du pied monte jusqu'a 11 mm sous G et
# s'elargit a 17,2 mm autour du switch ; logement ouvert sur la face -y (cote corps), fils sortis par ce logement.
L_TARSE = None
Y_FAX = -1.5                    # axe de la pointe (milieu du bloc y -8 .. 5)
FOOT_Y = (-8.0, 5.0)
SW_FP, SW_HOLE_S, SW_PITCH = 7.4, 2.5, 6.5
PIN_OFF = 2.7                   # V2.4d : tige D4,8 -> goupille rapprochee (meplat 1 mm de profondeur)
SW_GAP = 0.8                    # jeu pointe / poussoir du switch, pointe en l'air (V2.1c)


def _lt():
    return norm(sub(S['F'], S['G']))


def foot_dims():
    L = _lt()
    d = {}
    d['L'] = L
    d['shoulder'] = L - 2 * R_BALL                       # epaulement de la bille (fixe : la pointe ne bouge pas)
    d['sleeve_end'] = d['shoulder'] - COURSE - GARDE_TETE  # V2.4 : bout du tarse recule de GARDE_TETE
    d['bore0'] = d['shoulder'] - COURSE - L_GUIDE        # inchange (switch, goupille aux memes places)
    d['plunger_top'] = d['bore0'] - 0.5                  # 20.1
    # V2.1c : switch recule de 0,8 mm. Avant, la course de 1,5 mm de la pointe enfoncait le poussoir de 1,5 mm alors que
    # le D2F n'a que ~0,9 mm de course totale (FP 7,4 - corps 6,5) : la pointe aurait ecrase le switch a chaque appui.
    # Maintenant : jeu 0,8 en l'air, declenchement apres ~1,3 mm (pre-course 0,5), poussoir enfonce de 0,7 en butee.
    # Les avant-trous oblongs +-1 mm permettent de regler au montage.
    d['sw_base'] = d['plunger_top'] - SW_FP - SW_GAP        # 11.9
    d['pin'] = d['bore0'] + 13.35                        # V2.4 : 37,0 -> 34,0 (3 mm de paroi avant le logement du ressort)
    d['block0'] = 11.0
    return d


def _loc(shape):
    """Place un solide construit en repere local du tarse (X = le long de G -> F, Z = normale dans le plan, Y = y) en pose au sol."""
    u = _ax_tarse()
    a = math.degrees(math.atan2(u[1], u[0]))
    x, z = uv2x(S['G'])
    return shape.rotate((0, 0, 0), (0, 1, 0), -a).translate((x, 0, z))


def _lbox(s0, s1, t0, t1, y0, y1):
    return cq.Workplane('XY').box(s1 - s0, y1 - y0, t1 - t0).translate(((s0 + s1) / 2, (y0 + y1) / 2, (t0 + t1) / 2))


def _lcyl_s(r, s0, s1, t=0.0, y=Y_FAX):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, s1 - s0, cq.Vector(s0, y, t), cq.Vector(1, 0, 0)))


def _lcyl_y(r, s, t, y0, y1):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(s, y0, t), cq.Vector(0, 1, 0)))


def tarse():
    y0, y1 = SL[1]
    d = foot_dims()
    t = bar(S['G'], S['F'], HW_BONE, R_BONE, 1.0, y0, y1)
    t = t.union(bar(S['G'], S['Q5'], HW_ARM, R_BONE, R_ARM, y0, y1))
    t = anchor_cut(anchor_cut(t, 'G', 'tarse'), 'Q5', 'tarse')
    # bloc du pied (repere local) : large (17,2) autour du switch, 14 ensuite, jusqu'au fourreau
    s_end = d['sleeve_end']
    pts = [(d['block0'], -8.6), (d['sw_base'] + 9.0, -8.6), (d['sw_base'] + 13.0, -7.0), (s_end, -7.0),
           (s_end, 7.0), (d['sw_base'] + 13.0, 7.0), (d['sw_base'] + 9.0, 8.6), (d['block0'], 8.6)]
    blk = cq.Workplane('XZ', origin=(0, FOOT_Y[1], 0)).polyline([(p[0], p[1]) for p in pts]).close().extrude(FOOT_Y[1] - FOOT_Y[0])
    # Workplane XZ : coordonnees locales (x, z) ; extrude vers -y (normale du plan XZ = -y)
    blk = blk.edges('|Y').fillet(1.0)
    # outils d'enlevement (repere local)
    # alesage de la pointe
    loc = (_lcyl_s(D_BORE / 2, d['plunger_top'] - COURSE - 0.4, d['L'] + 2))   # V2.1c : la pointe enfoncee remonte de 1,5
    loc = loc.union(_lbox(d['sleeve_end'], d['L'] + 10, -12, 12, -12, 12))   # bout de l'os : place de la bille
    loc = loc.union(_lcyl_s(LAMAGE_RP[0] / 2, d['sleeve_end'] - LAMAGE_RP[1], d['sleeve_end'] + 1))   # V2.4 : logement du ressort
    # logement du switch (ouvert face -y) + place des cosses cote genou
    sw0 = d['sw_base']
    loc = loc.union(_lbox(sw0 - 0.3, d['bore0'], -SW[0] / 2 - 0.2, SW[0] / 2 + 0.2, FOOT_Y[0] - 1, Y_FAX + SW[2] / 2 + 0.2))   # jusqu'a l'alesage (comme la 4C)
    loc = loc.union(_lbox(sw0 - 4.5, sw0, -5.0, 5.0, FOOT_Y[0] - 1, Y_FAX + SW[2] / 2 + 0.2))
    # passage du poussoir entre switch et alesage
    # passage du poussoir entre switch et alesage : OUVERT jusqu'a la face -y (V2.1c, montage : sinon le poussoir bute
    # dans la paroi quand on glisse le switch dans son logement)
    loc = loc.union(_lbox(sw0 + SW[1] - 0.01, d['bore0'], -1.6, 1.6, FOOT_Y[0] - 1, Y_FAX + 2.0))
    # avant-trous des vis du switch (M2 dans le PLA) et trou de goupille D2,2 traversant
    for tt in (-SW_PITCH / 2, SW_PITCH / 2):          # avant-trous oblongs +-1 mm (reglage du point de declenchement, comme la 4C)
        for ds in (-1.0, -0.5, 0.0, 0.5, 1.0):
            loc = loc.union(_lcyl_y(0.85, sw0 + SW_HOLE_S + ds, tt, Y_FAX, FOOT_Y[1] - 0.8))
    # sortie des fils (V2.1c) : rainure 2,6 x 2,6 sur la face -y, du logement des cosses au flanc t < 0 (cote hanche)
    loc = loc.union(_lbox(sw0 - 3.9, sw0 - 1.3, -9.6, -3.0, FOOT_Y[0] - 1, FOOT_Y[0] + 2.6))
    loc = loc.union(_lcyl_y(1.1, d['pin'], PIN_OFF, FOOT_Y[0] - 1, FOOT_Y[1] + 1))
    # col renforce (V2.1c) : entre s 6,7 et 12 le logement des cosses evidait l'os (parois de 1 mm) ; le bloc remonte
    # jusqu'a 6 mm au-dessus du switch, mais seulement cote -y (y <= 3) pour ne pas toucher la tete du tibia (plan 2)
    col = _lbox(sw0 - 8.0, d['block0'] + 1.0, -8.0, 8.0, FOOT_Y[0], SL[1][1])      # V2.2 : -6 -> -8 (vis centrale du capot)
    col = col.edges('|Y').fillet(1.0)
    # V2.2 : avant-trou M2 de la vis centrale du capot de switch + 2 oreilles d'ancrage du ressort du switch
    # V2.4 : capot + ressort du switch SUPPRIMES (Abdess : le switch reste apparent, tenu par ses 2 vis M2 x 8)
    ears = None
    for sg in ():
        e = _lbox(EAR_S - 2.5, EAR_S + 2.5, min(sg * 8.0, sg * 12.2), max(sg * 8.0, sg * 12.2), FOOT_Y[0], FOOT_Y[0] + 5.0)
        e = e.edges('|Y').fillet(1.2)
        e = e.cut(_lcyl_y(0.85, EAR_S, sg * (8.6 + 1.8), FOOT_Y[0] - 1, FOOT_Y[0] + 6))
        ears = e if ears is None else ears.union(e)
    r = t.union(_loc(blk)).union(_loc(col))
    return (r.union(_loc(ears)) if ears is not None else r).cut(_loc(loc))


# ---------- CAPOT DU SWITCH + RESSORT DU SWITCH (V2.2) ----------
# Capot PLA 1,2 mm sur la face -y du logement : ferme le logement (switch + cosses + rainure des fils). Une semelle
# de 3,5 mm appuie sur le dos du switch (empreintes pour les 2 tetes de vis M2 x 8 du switch). Tenu cote genou par la
# vis centrale M2 x 6 (dans le col du tarse) et cote pointe par le ressort du switch : ressort de traction D3 accroche
# aux 2 oreilles de part et d'autre du switch, qui passe sur le capot et plaque capot + switch (le switch reste en
# appui meme si ses vis se desserrent).
CAP_T = 1.2


def _cap_dims():
    d = foot_dims()
    return d['sw_base'] - 8.0 + 0.5, d['sw_base'] + SW[1] + 0.8


CAP_SCREW = None
EAR_S = None


def _init_cap():
    global CAP_SCREW, EAR_S
    d = foot_dims()
    CAP_SCREW = (d['sw_base'] - 6.0, 0.0)
    EAR_S = d['sw_base'] + SW[1] / 2


_init_cap()


def capot_switch():
    d = foot_dims()
    sw0 = d['sw_base']
    s0, s1 = _cap_dims()
    c = _lbox(s0, s1, -7.4, 7.4, FOOT_Y[0] - CAP_T, FOOT_Y[0])
    c = c.edges('|Y').fillet(1.5)
    y_sw = Y_FAX - SW[2] / 2                                   # dos du switch
    pad = _lbox(sw0 + 0.3, sw0 + SW[1] - 0.3, -SW[0] / 2 + 0.3, SW[0] / 2 - 0.3, FOOT_Y[0] - 0.01, y_sw - 0.1)
    c = c.union(pad)
    c = c.cut(_lcyl_y(1.15, CAP_SCREW[0], CAP_SCREW[1], -20, 20))
    for tt in (-SW_PITCH / 2, SW_PITCH / 2):                     # empreintes des tetes M2 (avec le reglage +-1)
        for ds in (-1.0, -0.5, 0.0, 0.5, 1.0):
            c = c.cut(_lcyl_y(2.2, sw0 + SW_HOLE_S + ds, tt, y_sw - 1.6, y_sw + 1))
    return _loc(c)


def vis_capot():
    """Vis centrale M2 x 6 (ISO 7380 tete bombee) du capot."""
    y_h = FOOT_Y[0] - CAP_T
    v = _lcyl_y(1.75, CAP_SCREW[0], CAP_SCREW[1], y_h - 1.1, y_h).union(_lcyl_y(0.8, CAP_SCREW[0], CAP_SCREW[1], y_h, y_h + 6.0))
    return _loc(v)


def pointe(i=ST):
    """Pointe coulissante (comme la 4C) : tige D7,8 + bout spherique R6 (epaulement = butee), meplat pour la goupille.
    V2.1c : un seul solide de revolution (STL etanche) ; meplat a 0,3 mm de la goupille (jeu d'impression)."""
    d = foot_dims()
    s_top, s_sh, s_eq = d['plunger_top'], d['shoulder'], d['L'] - R_BALL
    r = D_PLUNGER / 2
    s_n = d['sleeve_end'] - LAMAGE_RP[1] - COURSE - 0.3  # V2.4b : debut du col D5,2 (libre dans le ressort sur toute la course)
    prof = (cq.Workplane('XY').moveTo(s_top, 0).lineTo(s_top, r).lineTo(s_sh, r).lineTo(s_sh, R_BALL).lineTo(s_eq, R_BALL)
            .threePointArc((s_eq + R_BALL * math.cos(math.radians(45)), R_BALL * math.sin(math.radians(45))),
                            (s_eq + math.sqrt(R_BALL ** 2 - 0.25), 0.5)).lineTo(s_eq + math.sqrt(R_BALL ** 2 - 0.25), 0).close())
    # (bout : meplat D1 au pole, evite un sommet degenere dans le STL ; invisible a l'usage)
    p = prof.revolve(360, (0, 0, 0), (1, 0, 0)).translate((0, Y_FAX, 0))
    s0 = d['pin'] - 1.0
    # V2.4 : la bille ne bute plus sur le tarse (garde 4 mm) -> c'est la GOUPILLE qui arrete la pointe a 1,5 mm de course
    # (bout du meplat a pin + 0,95 + COURSE) : le switch D2F n'est jamais ecrase (enfonce de 0,7 sur 0,9 possible)
    p = p.cut(_lbox(s0, d['pin'] + 0.95 + COURSE, PIN_OFF - 1.3, 6.0, Y_FAX - 5, Y_FAX + 5))
    return p if i is None else _loc(p)


def ressort_pied(i=ST):
    """V2.4 : ressort de rappel de la pointe (compression, achat), du fond du lamage a l'epaulement de la bille, pointe en l'air."""
    d = foot_dims()
    s0, s1 = d['sleeve_end'] - LAMAGE_RP[1], d['shoulder']
    rm, w = (RESSORT_PIED['De'] - RESSORT_PIED['d']) / 2, RESSORT_PIED['d']
    L = s1 - s0
    # V2.4 : spires d'extremite RAPPROCHEES ET MEULEES (bouts plats, pas de crochet) : helice sur toute la longueur,
    # 2 spires mortes (tores) aux bouts, puis coupe plane a 0 et L (appui plat dans le lamage et sur l'epaulement)
    pitch = (L - 2 * w) / RESSORT_PIED['n']
    hx = cq.Wire.makeHelix(pitch, L - w, rm, center=cq.Vector(0, 0, w / 2), dir=cq.Vector(0, 0, 1))
    prof = cq.Workplane('XZ', origin=(rm, 0, w / 2)).circle(w / 2 * 0.98)
    sp = prof.sweep(cq.Workplane().add(hx), isFrenet=True)
    for z in (w / 2, L - w / 2):
        sp = sp.union(cq.Workplane().add(cq.Solid.makeTorus(rm, w / 2, cq.Vector(0, 0, z), cq.Vector(0, 0, 1))))
    sp = sp.intersect(cq.Workplane().add(cq.Solid.makeCylinder(rm + w, L - 0.1, cq.Vector(0, 0, 0.05), cq.Vector(0, 0, 1))))
    sp = sp.rotate((0, 0, 0), (0, 1, 0), 90).translate((s0, Y_FAX, 0))
    return sp if i is None else _loc(sp)


def _ressort_z(De, w, L, n):
    """Ressort de compression le long de z, de 0 a L : spires d'extremite rapprochees et meulees (bouts plats)."""
    rm = (De - w) / 2
    pitch = (L - 2 * w) / n
    hx = cq.Wire.makeHelix(pitch, L - w, rm, center=cq.Vector(0, 0, w / 2), dir=cq.Vector(0, 0, 1))
    sp = cq.Workplane('XZ', origin=(rm, 0, w / 2)).circle(w / 2 * 0.98).sweep(cq.Workplane().add(hx), isFrenet=True)
    for z in (w / 2, L - w / 2):
        sp = sp.union(cq.Workplane().add(cq.Solid.makeTorus(rm, w / 2, cq.Vector(0, 0, z), cq.Vector(0, 0, 1))))
    return sp.intersect(cq.Workplane().add(cq.Solid.makeCylinder(rm + w, L - 0.1, cq.Vector(0, 0, 0.05), cq.Vector(0, 0, 1))))


def ressort_cb():
    """V2.4 : ressort de la bielle cb (De 8, fil 1,4) dessine precharge entre le fond du tube et le bout de la tige."""
    q4, q5 = S['Q4'], S['Q5']
    d = unit(sub(q5, q4))
    t0 = 7.0
    a, b = t0 + 3.0, t0 + 3.0 + SPRING['L0'] - SPRING['pre'] / SPRING['k']
    sp = _ressort_z(SPRING['De'], SPRING['d'], b - a, 6)
    ang = math.degrees(math.atan2(d[0], d[1]))          # z -> (d_u, 0, d_v)
    x, z = uv2x(add(q4, mul(d, a)))
    return sp.rotate((0, 0, 0), (0, 1, 0), ang).translate((x, CB_Y, z))


def switch_d2f():
    """Micro-switch Omron D2F (12,8 x 6,5 x 5,8) + poussoir, en ligne au-dessus de la pointe."""
    d = foot_dims()
    sw0 = d['sw_base']
    b = _lbox(sw0, sw0 + SW[1], -SW[0] / 2, SW[0] / 2, Y_FAX - SW[2] / 2, Y_FAX + SW[2] / 2)
    for tt in (-SW_PITCH / 2, SW_PITCH / 2):
        b = b.cut(_lcyl_y(1.1, sw0 + SW_HOLE_S, tt, Y_FAX - 5, Y_FAX + 5))
    b = b.union(_lbox(sw0 + SW[1], sw0 + SW_FP, -1.0, 1.0, Y_FAX - 1.0, Y_FAX + 1.0))   # poussoir en position libre
    for tt in (-4.5, 0.0, 4.5):                                  # 3 cosses
        b = b.union(_lbox(sw0 - 3.5, sw0, tt - 0.4, tt + 0.4, Y_FAX - 0.25, Y_FAX + 0.25))
    return _loc(b)


def vis_pied():
    """2 vis M2 x 8 du switch (tete face -y du switch) + goupille M2 x 16 tete face +y, ecrou face -y."""
    d = foot_dims()
    sw0 = d['sw_base']
    v = None
    for tt in (-SW_PITCH / 2, SW_PITCH / 2):
        y_h = Y_FAX - SW[2] / 2
        s = _lcyl_y(1.9, sw0 + SW_HOLE_S, tt, y_h - 1.3, y_h).union(_lcyl_y(0.8, sw0 + SW_HOLE_S, tt, y_h, y_h + 8.0))   # tige au diametre du noyau (V2.1c : pas d'interference affichee dans SolidWorks)
        v = s if v is None else v.union(s)
    g = _lcyl_y(1.9, d['pin'], PIN_OFF, FOOT_Y[1], FOOT_Y[1] + 1.3).union(_lcyl_y(0.95, d['pin'], PIN_OFF, FOOT_Y[1] - 16, FOOT_Y[1]))
    g = g.union(_lcyl_y(2.2, d['pin'], PIN_OFF, FOOT_Y[0] - 1.6, FOOT_Y[0]).cut(_lcyl_y(1.0, d['pin'], PIN_OFF, -20, 20)))
    return _loc(v.union(g))


def bielle(k1, k2, sl, r1=None, r2=None, hw=HW_CPL):
    y0, y1 = SL[sl]
    r1 = eye(k1) if r1 is None else r1
    r2 = eye(k2) if r2 is None else r2
    b = bar(S[k1], S[k2], hw, r1, r2, y0, y1)
    return b.cut(hole(bore(k1), S[k1])).cut(hole(bore(k2), S[k2]))


def bielle_cA1():
    return bielle('A', 'C1', 4, hw=4.5)


def bielle_cA2():
    return bielle('A', 'C2', 3)


def bielle_c2():
    return bielle('P2', 'Q2', 1)


def bielle_ca():
    return bielle('P3', 'Q3', 4)


def bielle_cb():
    """Bielle du tarse a ressort : corps (oeil Q4 + tube) et tige (oeil Q5), vis M3 de butee dans une lumiere."""
    y0, y1 = SL[0]
    q4, q5 = S['Q4'], S['Q5']
    d = unit(sub(q5, q4))
    Lc = norm(sub(q5, q4))
    t0, t1 = 7.0, 7.0 + 39.0                  # V2.4 : tube de 7 a 46 mm (avant 41) : la tige est guidee sur 11,75 mm au lieu de 6,75
    corps = bar(q4, add(q4, mul(d, t0 + 1)), HW_CPL, R_CPL, HW_CPL, y0, y1)
    x, z = uv2x(add(q4, mul(d, t0)))
    tube = cq.Workplane().add(cq.Solid.makeCylinder(CB_TUBE[0] / 2, t1 - t0, cq.Vector(x, CB_Y, z), cq.Vector(d[0], 0, d[1])))
    corps = corps.union(tube)
    x, z = uv2x(add(q4, mul(d, t0 + 3.0)))
    corps = corps.cut(cq.Workplane().add(cq.Solid.makeCylinder(CB_TUBE[1] / 2, t1 - t0, cq.Vector(x, CB_Y, z), cq.Vector(d[0], 0, d[1]))))
    corps = corps.cut(hole(bore('Q4'), q4))
    # trou de la vis de butee (M3, selon y) a 34 mm de Q4
    corps = corps.cut(hole(1.6, add(q4, mul(d, t0 + CB_STOP)), CB_Y - 8, CB_Y + 8))
    # V2.4 : teton de centrage du ressort au fond du tube
    x, z = uv2x(add(q4, mul(d, t0 + 3.0 - 0.01)))
    corps = corps.union(cq.Workplane().add(cq.Solid.makeCylinder(CB_SPIGOT[0] / 2, CB_SPIGOT[1], cq.Vector(x, CB_Y, z), cq.Vector(d[0], 0, d[1]))))
    # tige
    r0 = t0 + 3.0 + SPRING['L0'] - SPRING['pre'] / SPRING['k']     # bout de la tige = longueur du ressort precharge
    x, z = uv2x(add(q4, mul(d, r0)))
    tige = cq.Workplane().add(cq.Solid.makeCylinder(CB_ROD / 2, Lc - R_CPL - r0 + 1, cq.Vector(x, CB_Y, z), cq.Vector(d[0], 0, d[1])))
    # V2.2 : la partie plate de la tige commence apres la course + 1,5 mm (en V2.1 elle commencait 1,5 mm apres le
    # tube : des 1,5 mm d'ecrasement du ressort elle cognait le bout du tube)
    # V2.4 : teton de centrage du ressort au bout de la tige (cote Q4)
    x, z = uv2x(add(q4, mul(d, r0 - CB_SPIGOT[1])))
    tige = tige.union(cq.Workplane().add(cq.Solid.makeCylinder(CB_SPIGOT[0] / 2, CB_SPIGOT[1] + 0.01, cq.Vector(x, CB_Y, z), cq.Vector(d[0], 0, d[1]))))
    tige = tige.union(bar(add(q4, mul(d, t1 + CB_TRAVEL + HW_CPL + 1.0)), q5, HW_CPL, HW_CPL, R_CPL, y0, y1))
    # lumiere : la vis de butee est en bout de lumiere cote Q5 au repos, la tige peut rentrer de 5 mm
    a = add(q4, mul(d, t0 + CB_STOP))
    b = add(q4, mul(d, t0 + CB_STOP + CB_TRAVEL))
    tige = tige.cut(bar(a, b, 1.65, 1.65, 1.65, CB_Y - 8, CB_Y + 8))
    tige = tige.cut(hole(bore('Q5'), q5))
    return corps, tige


# ============================== TRANSMISSION ==============================
def coulisseau():
    """Plaque du coulisseau (pose au sol) : axe A, chariot MGN9C visse dessus, CREMAILLERE m1,5 VENUE DE MATIERE (V2.3)."""
    y0, y1 = Y_SL
    n0, n1 = NERV[0], N_RACK_BACK + 0.0
    pts = [rail_pt(n0, COUL_T[0]), rail_pt(n1, COUL_T[0]), rail_pt(n1, COUL_T[1]), rail_pt(n0, COUL_T[1])]
    c = slab(pts, Y_SL[0], Y_PL1)
    # V2.4b : nervure de roulement des galets
    c = c.union(slab([rail_pt(NERV[0], COUL_T[0]), rail_pt(NERV[1], COUL_T[0]), rail_pt(NERV[1], COUL_T[1]), rail_pt(NERV[0], COUL_T[1])],
                     Y_PL1 - 0.01, Y_COUL[1]))
    # rainures pour les tetes des vis des galets +n (balayage sur la course de 15 mm + 1 mm)
    for tg in GAL['t']:
        a0, a1 = tg - VIS_GAL['rh'] - 1.0, tg + 15.0 + VIS_GAL['rh'] + 1.0
        nc = GAL['n'][1]
        c = c.cut(slab([rail_pt(nc - 3.4, a0), rail_pt(nc + 3.4, a0), rail_pt(nc + 3.4, a1), rail_pt(nc - 3.4, a1)],
                       GAL['y0'] - VIS_GAL['kh'] - 0.4, Y_PL1 + 1))
    c = c.cut(hole(bore('A', 'coulisseau'), S['A']))
    # V2.2 : ecrou M4 (ISO 4032, 7 sur plats, 3,2) dans une poche HEXAGONALE 7,15 sur plats x 3,5 cote chariot (en V2.1
    # poche ronde D8,2 : l'ecrou tournait). La vis tire l'ecrou contre le fond de la poche.
    c = c.cut(slab([add(S['A'], (7.15 / math.sqrt(3) * math.cos(math.pi / 3 * i), 7.15 / math.sqrt(3) * math.sin(math.pi / 3 * i))) for i in range(6)],
                   y1 - 3.5, y1 + 1))
    c = c.edges('|Y').fillet(1.5) if False else c
    c = c.union(_dents_cremaillere())
    return c


def _queue_aronde(jeu, t0, t1, a=None, y_bout=None):
    """V2.4 : languette en queue d'aronde (section n, y), tete large cote coulisseau, pied a la joue. jeu > 0 : rainure."""
    a = a if a is not None else P(ST, 'A')
    yt, yp = QA['y_tete'] - jeu, (y_bout if y_bout is not None else Y_JOUE[0] + 0.5)
    lt, lp = QA['l_tete'] / 2 + jeu, QA['l_pied'] / 2 + jeu
    k = (lt - lp) / (Y_JOUE[0] - QA['y_tete'])
    lb = lt - k * (yp - yt)
    import cadquery as _cq
    sec = [(-lt, yt), (lt, yt), (lb, yp), (-lb, yp)]
    # V2.4 : extrusion le long de z puis ROTATION autour de y (pas de transformGeometry : faces planes conservees)
    w = _cq.Workplane('XY').polyline(sec).close().extrude(t1 - t0).translate((0, 0, -t1))   # x = n, y = y, -z = t
    w = w.rotate((0, 0, 0), (0, 1, 0), -math.degrees(math.atan2(NV[1], NV[0])))
    x0, z0 = uv2x(rail_pt(0, 0, a))
    return w.translate((x0, 0, z0))


def languette():
    """Languette fixe de la glissiere (venue de matiere sur la joue), du rail V2.3 : t -30 .. 20 autour de A au sol."""
    return _queue_aronde(0.0, RAIL_T[0], RAIL_T[1])


def hors_dentures(c):
    """V2.3 : vrai si le point (repere racine) est dans la zone des dents de la cremaillere (pas de conge sur un profil d'engrenage)."""
    uv = (c.x - HX, c.z - HZ)
    return dot(sub(uv, P(ST, 'A')), NV) > N_RACK_BACK - 0.2


def _t_contact():
    """Abscisse (le long du rail, relative a A au sol) du point de contact pignon / cremaillere en pose au sol."""
    a_st = P(ST, 'A')
    return dot(sub(PIN_UV, a_st), DV)


def _dents_cremaillere():
    """Barre + dents (profil cremaillere 20 deg, m1,5) en pose au sol, y 23 .. 33. Un CREUX est centre sur le contact au sol."""
    y0, y1 = Y_RACK
    p = math.pi * M_GEAR
    tc = _t_contact()
    bar_ = slab([rail_pt(N_RACK_BACK - 0.01, RACK_T[0]), rail_pt(N_ROOT + 0.01, RACK_T[0]), rail_pt(N_ROOT + 0.01, RACK_T[1]),
                 rail_pt(N_RACK_BACK - 0.01, RACK_T[1])], y0, y1)
    # epaisseur de dent sur la primitive : p/2 - 2 x jeu ; flancs inclines de 20 deg
    s_half = p / 4 - JEU_FLANC
    tn = math.tan(PA)
    k0 = math.floor((RACK_T[0] - tc) / p) - 1
    teeth = []
    for k in range(k0, k0 + 40):
        tm = tc + p / 2 + k * p                       # milieu de dent
        if tm - p / 2 < RACK_T[0] - 1e-6 or tm + p / 2 > RACK_T[1] + 1e-6:
            continue
        hr, ht = N_PITCH - N_ROOT, N_TIP - N_PITCH
        q = [rail_pt(N_ROOT, tm - s_half - hr * tn), rail_pt(N_TIP, tm - s_half + ht * tn),
             rail_pt(N_TIP, tm + s_half - ht * tn), rail_pt(N_ROOT, tm + s_half + hr * tn)]
        teeth.append(slab(q, y0, y1))
    r = bar_
    for t in teeth:
        r = r.union(t)
    return r


def cremaillere(i=ST):
    """V2.3 : la cremaillere fait partie du coulisseau (garde pour compatibilite : renvoie les dents seules)."""
    d = sub(P(i, 'A'), P(ST, 'A'))
    return _dents_cremaillere().translate((d[0], 0, d[1]))


_PROFIL = []


def _profil_pignon():
    if _PROFIL:
        return list(_PROFIL[0])
    _PROFIL.append(_profil_pignon_calc())
    return list(_PROFIL[0])


def _profil_pignon_calc():
    """Profil (u, v) du pignon Z14 m1,5 TAILLE PAR LA CREMAILLERE (enveloppe exacte, avec la legere sous-coupe de Z14),
    en pose au sol : une DENT pointe vers la cremaillere (-NV) au contact. Jeu d'impression : outil epaissi de JEU_FLANC."""
    from shapely.geometry import Polygon, Point
    from shapely import affinity
    p = math.pi * M_GEAR
    ra, hf = R_PIN + M_GEAR, 1.25 * M_GEAR
    blank = Point(0, 0).buffer(ra, 256)
    # repere local : centre (0,0), cremaillere sous le pignon (y < 0), primitive y = -R, x le long du rail
    s_half = p / 4 + JEU_FLANC                       # demi-epaisseur de la dent d'OUTIL (= creux du pignon) a la primitive
    tn = math.tan(PA)
    def outil(dx):
        polys = []
        for k in range(int(-abs(dx) / p) - 3, int(abs(dx) / p) + 4):
            xm = dx + k * p                          # dent d'outil centree en x = 0 a phi = 0 -> creux du pignon en bas
            ht = hf                                  # l'outil coupe jusqu'au pied (1,25 m)
            hb = M_GEAR + 3.0
            polys.append(Polygon([(xm - s_half - hb * tn, -R_PIN - hb), (xm - s_half + ht * tn, -R_PIN + ht),
                                  (xm + s_half - ht * tn, -R_PIN + ht), (xm + s_half + hb * tn, -R_PIN - hb)]))
        return polys
    g = blank
    n = 1100                                          # roulement sur un tour complet (toutes les dents taillees)
    for j in range(-n, n + 1):
        phi = j / n * math.pi
        for poly in outil(R_PIN * phi):
            g = g.difference(affinity.rotate(poly, -phi, origin=(0, 0), use_radians=True))
    g = g.simplify(0.005)
    # a phi = 0 un CREUX est en bas ; on tourne d'un demi-pas pour mettre une DENT en bas (creux de cremaillere au contact)
    g = affinity.rotate(g, math.pi / Z_PIN, origin=(0, 0), use_radians=True)
    # repere local -> (u, v) : y local = NV (le pignon est du cote +n), x local = DV
    pts = []
    for (x, y) in list(g.exterior.coords)[:-1]:
        pts.append(add(PIN_UV, add(mul(DV, x), mul(NV, y))))
    return pts


HUB_Y = (Y_RACK[1], Y_RACK[1] + 3.6)    # (V2.3)
R_HUB = 7.0


def pignon(i=ST):
    """V2.4 : pignon m1,5 Z14 TOUT PLA d'une piece : fut R8 vers le servo avec empreinte du palonnier en croix (bras recoupes
    a D14, moyeu cannele du palonnier dans un logement D10,4), denture 23 .. 33, tourillon D8 dans la douille laiton de la joue.
    Imprime debout (axe vertical, empreinte en bas). Tourne de s / R_PIN avec la course."""
    y0, y1 = Y_RACK
    s = norm(sub(P(i, 'A'), P(ST, 'A')))
    g = slab(_profil_pignon(), y0, y1)
    g = g.union(cyl_y(FUT['r'], FUT['y0'], y0 + 0.01, PIN_UV))
    g = g.union(cyl_y(TOUR['r'] - 0.05, y1 - 0.01, TOUR['y1'], PIN_UV))
    # empreinte du palonnier : moyeu + croix
    yb = FUT['y0'] - 1
    g = g.cut(cyl_y(FUT['moyeu_r'], yb, FUT['y0'] + FUT['moyeu_h'], PIN_UV))
    ya = FUT['y0'] + FUT['moyeu_h'] - 0.5 - FUT['croix_h']
    for d_ in ((DV, NV), (NV, DV)):
        a_, b_ = d_
        pts = [add(PIN_UV, add(mul(a_, sa * FUT['croix_r']), mul(b_, sb * FUT['croix_l'] / 2))) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        g = g.cut(slab(pts, ya, FUT['y0'] + FUT['moyeu_h'] - 0.5))
    g = g.cut(hole(1.6, PIN_UV, yb, TOUR['y1'] + 1))           # passage tournevis / vis du palonnier
    x, z = uv2x(PIN_UV)
    return g.rotate((x, 0, z), (x, 1, z), math.degrees(s / R_PIN))   # s = remontee depuis la pose au sol


def palonnier(i=ST):
    """Palonnier en croix du MG996R (fourni), bras recoupes a D14 (achat : aucun)."""
    yb, yt = Y_SERVO_TOP + 2.0, FUT['y0'] + FUT['moyeu_h'] - 0.5
    ya = yt - FUT['croix_h']
    g = cyl_y(FUT['moyeu_r'] - 0.2, yb, yt, PIN_UV)
    for a_, b_ in ((DV, NV), (NV, DV)):
        pts = [add(PIN_UV, add(mul(a_, sa * (FUT['croix_r'] - 0.3)), mul(b_, sb * (FUT['croix_l'] / 2 - 0.2)))) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        g = g.union(slab(pts, ya + 0.1, yt))
    s = norm(sub(P(i, 'A'), P(ST, 'A')))
    x, z = uv2x(PIN_UV)
    return g.cut(hole(1.5, PIN_UV)).rotate((x, 0, z), (x, 1, z), math.degrees(s / R_PIN))


def bague_pignon():
    """V2.4e : bague PLA imprimee D11 / D8,3 x 6 (remplace le tube laiton 10 x 1), emmanchee dans la joue."""
    return cyl_y(SLV_B / 2, Y_JOUE[0], Y_JOUE[1], PIN_UV).cut(hole(R_BAGUE_I, PIN_UV))


def rondelle_pignon():
    """Rondelle PTFE 8,2 x 14 x 0,5 entre pignon et joue."""
    return cyl_y(7.0, Y_RACK[1] + 0.02, Y_JOUE[0] - 0.02, PIN_UV).cut(hole(4.1, PIN_UV))


def rail_mgn():
    y0, y1 = Y_JOUE[0] - MGN_RH, Y_JOUE[0]
    pts = [rail_pt(-MGN_RW / 2, RAIL_T[0]), rail_pt(MGN_RW / 2, RAIL_T[0]), rail_pt(MGN_RW / 2, RAIL_T[1]), rail_pt(-MGN_RW / 2, RAIL_T[1])]
    return slab(pts, y0, y1)


RAIL_T = (-30.0, 20.0)     # rail de 50 mm, relatif a A au sol


def chariot(i=ST):
    a = P(i, 'A')
    y0, y1 = Y_CAR[0], Y_CAR[1] - 1.5
    pts = [rail_pt(-MGN_W / 2, -MGN_L / 2, a), rail_pt(MGN_W / 2, -MGN_L / 2, a), rail_pt(MGN_W / 2, MGN_L / 2, a), rail_pt(-MGN_W / 2, MGN_L / 2, a)]
    c = slab(pts, y0, y1)
    pts = [rail_pt(-MGN_RW / 2 - 0.3, -MGN_L, a), rail_pt(MGN_RW / 2 + 0.3, -MGN_L, a), rail_pt(MGN_RW / 2 + 0.3, MGN_L, a), rail_pt(-MGN_RW / 2 - 0.3, MGN_L, a)]
    return c.cut(slab(pts, Y_JOUE[0] - MGN_RH - 0.3, y1 + 1))


def servo_block():
    u0, u1, v0, v1 = SERVO_BOX
    case = box_uv(u0, u1, Y_SERVO_BOT, Y_SERVO_TOP, v0, v1)
    tabs = box_uv(SC_U - SERVO_TAB_SPAN / 2, SC_U + SERVO_TAB_SPAN / 2, Y_TAB[0], Y_TAB[1], v0, v1)
    boss = cyl_y(6.0, Y_SERVO_TOP - 0.01, Y_SERVO_TOP + 2.0, PIN_UV)
    return case.union(tabs).union(boss)


# ============================== COXA (fixe) ==============================
# C de lacet : reprise exacte de la 4C (coxa-996)
Y_C0, Y_C1 = -8.0, 8.0
Z_YAW_BOT = (-20.2, -17.2)
LIP = (11.0, 12.5, 3.0)
R_YAW_DISK = 13.0
YAW_HOLES = (7.5, 1.8, 8.4)
Z_YAW_TOP = (34.8, 39.8)
PIN_YAW = (7.2, 29.8)
X_WEB = (20.0, 24.0)
X_WEB_OUT = 28.0                # ame epaissie vers l'exterieur (8 mm) : le pied est 2,2 fois plus loin que sur la 4C

T_FRAME = 4.0
FRAME_Y = (Y_TAB[1], Y_TAB[1] + T_FRAME)          # cadre des pattes du servo 1.5 .. 5.5
T_TOP = 3.0                     # V2.4 : 4,5 -> 3 (coxa compacte)
Y_CRADLE = None   # fixe plus bas
T_FLOOR, T_BRIDE = 3.5, 3.0     # V2.4 : plancher 5 -> 3,5
TOP_V = (SERVO_BOX[3] + 0.4, SERVO_BOX[3] + 0.4 + T_TOP)   # toit au-dessus du servo
Y_CRADLE = Y_SERVO_BOT + 0.2


def _rack_sweep_uv(margin=1.0):
    """Enveloppe (u, v) du coulisseau + cremaillere sur toute la course (degagement du toit)."""
    pts = []
    for i in (UP, ST):
        a = P(i, 'A')
        for n in (NERV[0] - margin, N_TIP + margin):
            for t in (COUL_T[0] - SURCOURSE, COUL_T[1] + SURCOURSE):      # V2.4b : les bords de la fenetre = butees
                pts.append(rail_pt(n, t, a))
    return hull(pts)


def _galets_uv():
    return [rail_pt(nn, tt) for nn in GAL['n'] for tt in GAL['t']]


def _butees_pts():
    """V2.4b : 2 butees (venues de matiere sur la joue) dans l'axe de la nervure, 1,5 mm apres la course normale."""
    d_min, d_max = -15.0, 0.0
    out = []
    for t0, t1 in ((COUL_T[0] + d_min - SURCOURSE - 5.0, COUL_T[0] + d_min - SURCOURSE), (COUL_T[1] + d_max + SURCOURSE, COUL_T[1] + d_max + SURCOURSE + 5.0)):
        out.append([rail_pt(NERV[0] - 0.5, t0), rail_pt(NERV[1] + 0.5, t0), rail_pt(NERV[1] + 0.5, t1), rail_pt(NERV[0] - 0.5, t1)])
    return out


VERROU = dict(t0=22.2, t_nom=24.3, t_fond=COUL_T[1] + SURCOURSE, t_fin=COUL_T[1] + SURCOURSE + 5.0,
              n_ext=(NERV[0] - 11.0, None), t0_moins=14.5, y_bas=Y_SL[0] - 0.15, jeu=0.15)   # pas de levre basse : le plan 4 (bielle ca, tetes C2/P3) passe dessous


def _box_nt(n0, n1, t0, t1, y0, y1):
    return slab([rail_pt(n0, t0), rail_pt(n1, t0), rail_pt(n1, t1), rail_pt(n0, t1)], y0, y1)


def verrou():
    """V2.4f : VERROU D'APPUI (machoire fixe de la joue, cote sol). Au sol la bielle cA1 est perpendiculaire au rail :
    l'effort du pied (160 N, 350 N en marche) arrive sur A, 12 mm sous les galets -> couple de roulis 2-4 N.m que 4 galets
    au meme niveau ne tiennent pas. Sur les 5 derniers mm de la descente, le nez du coulisseau entre dans cette machoire
    (entree etagee = centrage) : au sol, plaque, nervure et dents sont tenues en n ET en y (levre basse sous la plaque,
    levre haute entre nervure et dents). Le coulisseau ne glisse pas pendant l'appui -> pas de frottement sous charge."""
    V, j_ = VERROU, VERROU['jeu']
    n0, n1 = V['n_ext'][0], POST[0] + 0.0
    yb, yt = V['y_bas'], Y_JOUE[0] + 0.01
    m = _box_nt(n0, N_TIP + 6.0, V['t0'], V['t_fin'], yb, yt)
    # liaison au poteau de la joue (descend jusqu'a la coxa) : bande cote +n
    def poche(e, t0, t1):
        p = _box_nt(NERV[0] - j_ - e, N_RACK_BACK + j_ + e, t0, t1, Y_SL[0] - j_ - e, Y_PL1 + j_ + e)
        p = p.union(_box_nt(NERV[0] - j_ - e, NERV[1] + j_ + e, t0, t1, Y_SL[0] - j_ - e, Y_COUL[1] + j_ + e))
        p = p.union(_box_nt(N_RACK_BACK - 0.3 - e, N_TIP + j_ + e, t0, t1, Y_SL[0] - j_ - e, Y_RACK[1] + j_ + e))
        return p
    m = m.cut(poche(0.0, V['t_nom'] - 0.01, V['t_fond']))
    for e, (a, b) in ((1.0, (V['t0'] - 1, V['t0'] + 0.7)), (0.6, (V['t0'] + 0.7, V['t0'] + 1.4)), (0.3, (V['t0'] + 1.4, V['t_nom']))):
        m = m.cut(poche(e, a, b))
    # paroi -n prolongee jusqu'a t 14,5 (reprend R1 = 1,35 x l'effort de cA1 : engagement 11,4 mm au lieu de 3,7) ;
    # cote +n la machoire ne peut pas descendre plus bas (tete de vis P3 du rotor)
    tm = V['t0_moins']
    w = _box_nt(n0, NERV[0] - j_, tm, V['t0'] + 0.01, yb, yt)
    for e, (a, b) in ((1.0, (tm - 1, tm + 0.7)), (0.6, (tm + 0.7, tm + 1.4)), (0.3, (tm + 1.4, tm + 2.1))):
        w = w.cut(_box_nt(NERV[0] - j_ - e, NERV[0], a, b, yb - 1, yt + 1))
    return m.union(w)


def galets():
    """V2.4b : 4 roulements 623ZZ (achat) + leurs 4 vis M3 x 10 ISO 7380 et ecrous (fixes)."""
    g = None
    for c in _galets_uv():
        b = cyl_y(GAL['r'], GAL['y0'], GAL['y0'] + GAL['w'], c).cut(hole(1.65, c))   # V2.4f : galets IMPRIMES PLA sur vis M3 (plus de 623ZZ)
        g = b if g is None else g.union(b)
    return g


def vis_galets():
    v = None
    yh = GAL['y0'] - 0.05
    for c in _galets_uv():
        s_ = cyl_y(VIS_GAL['rh'], yh - VIS_GAL['kh'], yh, c).union(cyl_y(1.45, yh, yh + VIS_GAL['L'], c))
        s_ = s_.union(_hexa(c, 5.5, Y_JOUE[1] - 2.4 - 0.4, Y_JOUE[1] - 0.4).cut(hole(1.4, c)))
        v = s_ if v is None else v.union(s_)
    return v


def coxa():
    # --- C de lacet ---
    yc0, yc1 = Y_C0, Y_C1
    bot = cyl_z(R_YAW_DISK, *Z_YAW_BOT).union(box(0, X_WEB[1], yc0, yc1, *Z_YAW_BOT))
    bot = bot.union(cyl_z(LIP[1], Z_YAW_BOT[1] - 0.01, Z_YAW_BOT[1] + LIP[2]).cut(cyl_z(LIP[0], Z_YAW_BOT[1] - 1, Z_YAW_BOT[1] + LIP[2] + 1)))
    top = cyl_z(8.7, *Z_YAW_TOP).union(box(0, X_WEB[1], yc0, yc1, *Z_YAW_TOP))
    top = top.union(cyl_z(PIN_YAW[0] / 2, PIN_YAW[1], Z_YAW_TOP[0] + 0.01))
    web = box(X_WEB[0], X_WEB[1], Y_IN[0], yc1, Z_YAW_BOT[0], Z_YAW_TOP[1]).union(
        box(X_WEB[1] - 0.01, X_WEB_OUT, Y_IN[0], 4.0, Z_YAW_BOT[0], Z_YAW_TOP[1]))   # surepaisseur : laisse passer la tete de la vis A
    c = bot.union(top).union(web)
    # --- flasque interieure (porte l'axe de hanche et le poteau) ---
    wu0, wu1 = X_WEB[0] - HX, X_WEB[1] - HX
    wv0, wv1 = Z_YAW_BOT[0] - HZ, TOP_V[1]
    pts = [(wu0, wv0), (wu1 + 6, wv0), (wu0, wv1), (wu1, wv1)] + disk((0, 0), 10.0) + disk(POST, 6.5) + \
          [(SERVO_BOX[0] - 2.0, TOP_V[1]), (SERVO_BOX[1] + 2, TOP_V[1]), (SERVO_BOX[1] + 2, TOP_V[0])]
    outline = hull(pts)
    inner = slab(outline, Y_IN[1] - 4.5, Y_IN[1])
    keep = [Point(0, 0).buffer(17), Point(*POST).buffer(12), box2(wu0 - 5, wu1 + 7, -60, 80),
            box2(-80, 80, TOP_V[0] - 7, 90), box2(SERVO_BOX[0] - 7, 80, SERVO_BOX[2] - 7, 90)]
    inner = inner.cut(windows(outline, keep, Y_IN[1] - 6, Y_IN[1] + 1))
    c = c.union(inner)
    hub = cyl_y(10.0, Y_HUB[0], Y_HUB[1], (0, 0))                     # moyeu de hanche (14.5 mm de portee)
    # degagement de la tete de vis P2 (tourne avec le rotor dans le plan 0) : secteur balaye + 1 mm
    a0, a1 = [math.atan2(P(i, 'P2')[1], P(i, 'P2')[0]) for i in (UP, ST)]
    rP = norm(S['P2'])
    sect = [(0, 0)] + [(14 * math.cos(a0 - 0.45 + (a1 - a0 + 0.9) * k / 20), 14 * math.sin(a0 - 0.45 + (a1 - a0 + 0.9) * k / 20)) for k in range(21)]
    hub = hub.cut(slab(sect, slot(0)[0] - SLOT_GAP - 0.01, Y_HUB[1] + 1).cut(cyl_y(rP - HEAD[3][0] - 1.0, -50, 50, (0, 0))))
    c = c.union(hub)
    # --- toit au-dessus du servo (de la flasque interieure jusqu'a la joue) ---
    roof = box_uv(wu0, SERVO_BOX[1] + 2.0, Y_CRADLE, Y_JOUE[0], TOP_V[0], TOP_V[1])     # V2.2 : affleure le fond du servo (bride)
    roof = roof.cut(box_uv(wu1 + 6, SERVO_BOX[1] - 5, Y_SERVO_BOT + 4, FRAME_Y[0] - 3, TOP_V[0] - 1, TOP_V[1] + 1))   # fenetre au-dessus du servo
    c = c.union(roof)
    # --- cadre des pattes du servo + paroi de bout (cote exterieur) ---
    u0, u1, v0, v1 = SERVO_BOX
    frame = box_uv(SC_U - SERVO_TAB_SPAN / 2 - 2, SC_U + SERVO_TAB_SPAN / 2 + 2, *FRAME_Y, v0 - 1.5, TOP_V[1])
    c = c.union(frame)
    endw = box_uv(u1 + 0.4, u1 + 3.4, Y_CRADLE, FRAME_Y[1], v0 + 4, TOP_V[1])
    c = c.union(endw)
    # V2.2 SUPPORT MOTEUR RIGIDE : berceau = plancher 5 mm sous le servo + paroi de bout cote arbre ; le servo est
    # enferme sur 5 faces (toit, plancher, 2 bouts, cadre des pattes) et la bride vissee ferme la 6e (fond du boitier).
    # Zone libre verifiee : les pieces mobiles restent sous v = 12,1 mm, le plancher commence a v = 16,6 (bossages 13,6).
    floor = box_uv(u0 - 3.4, u1 + 3.4, Y_CRADLE, FRAME_Y[1], v0 - 0.3 - T_FLOOR, v0 - 0.3)
    innw = box_uv(u0 - 3.4, u0 - 0.3, Y_CRADLE, FRAME_Y[1], v0 - 0.3 - T_FLOOR, TOP_V[1])
    c = c.union(floor).union(innw)
    # V2.4 : allegement du plancher et de la paroi interieure (le servo reste tenu par les bords)
    c = c.cut(box_uv(u0 + 7.0, u1 - 7.0, Y_CRADLE + 4.0, FRAME_Y[0] - 3.0, v0 - 0.3 - T_FLOOR - 1, v0 - 0.2).edges('|Y').fillet(2.0))
    # --- degagements ---
    c = c.cut(box_uv(u0 - 0.3, u1 + 0.3, Y_SERVO_BOT - 5, Y_SERVO_TOP + 0.3, v0 - 0.3, v1 + 0.3))     # boitier
    c = c.cut(box_uv(SC_U - SERVO_TAB_SPAN / 2 - 0.3, SC_U + SERVO_TAB_SPAN / 2 + 0.3, Y_SERVO_BOT - 5, Y_TAB[1], v0 - 0.3, v1 + 0.3))  # pattes
    c = c.cut(hole(FUT['r'] + 1.0, PIN_UV, Y_SERVO_TOP, Y_JOUE[0] + 1))                       # V2.4 : fut du pignon R8
    c = c.cut(hole(R_PIN + M_GEAR + 1.0, PIN_UV, Y_RACK[0] - 1.0, Y_JOUE[0]))               # V2.3 : pignon m1,5 (tete R 12)
    for du in (-SERVO_HOLES[0] / 2, SERVO_HOLES[0] / 2):
        for dv in (-SERVO_HOLES[1] / 2, SERVO_HOLES[1] / 2):
            c = c.cut(hole(1.0, (SC_U + du, PIN_UV[1] + dv), FRAME_Y[0] - 1, FRAME_Y[1] + 1))   # vis M2.5 x 10 autotaraudeuses
    # cremaillere : fenetre dans le toit
    c = c.cut(slab(_rack_sweep_uv(1.0), Y_SL[0] - 1.0, Y_RACK[1] + 1.0))
    for b_ in _butees_pts():                                                    # V2.4b : place des butees de la joue
        c = c.cut(slab(hull(b_ + [add(p_, mul(NV, 1.0)) for p_ in b_] + [add(p_, mul(NV, -1.0)) for p_ in b_]), Y_PL1 - 0.7, Y_JOUE[0] + 0.1))
    for g_ in _galets_uv():                                                     # V2.4b : galets + tetes de vis
        c = c.cut(hole(GAL['r'] + 1.0, g_, GAL['y0'] - VIS_GAL['kh'] - 1.0, Y_JOUE[0] + 0.1))
    # axe de hanche (D6, serre), poteau (vis M3 dans la flasque)
    c = c.cut(hole(SLV_B / 2 + 0.05, (0, 0), Y_HUB[0] - 1, Y_HUB[1] + 1))
    c = c.cut(hole(1.25, POST, Y_IN[0] - 1, Y_IN[1] + 1))
    # passages du cable du servo (arrondis) : sous la paroi de bout exterieure (deja ouverte) et dans la paroi interieure
    c = c.cut(box_uv(u0 - 4.5, u0 + 0.1, Y_SERVO_BOT + 1.5, Y_SERVO_BOT + 9.5, v0 + 0.5, v0 + 6.5).edges('|X').fillet(2.5))
    for (bu, bv0, bv1) in BRIDE_BOSSES():
        b = box_uv(bu - 3.5, bu + 3.5, Y_CRADLE, Y_CRADLE + 10.0, bv0, bv1)
        b = b.edges('|Y').fillet(1.5)
        c = c.union(b)
    for (bu, bv) in BRIDE_SCREWS():
        c = c.cut(hole(1.25, (bu, bv), Y_CRADLE - 1, Y_CRADLE + 9.0))       # avant-trous M3 (vis de bride)
    c = c.union(oeillet_coxa())          # V2.1c : oeillet des fils du switch sur la flasque interieure
    # trous de lacet
    c = c.cut(cyl_z(YAW_HOLES[2] / 2, Z_YAW_BOT[0] - 1, Z_YAW_BOT[1] + 0.5))
    for a in (0, 90, 180, 270):
        c = c.cut(cyl_z(YAW_HOLES[1] / 2, Z_YAW_BOT[0] - 1, Z_YAW_BOT[1] + 0.5, YAW_HOLES[0] * math.cos(d2r(a)), YAW_HOLES[0] * math.sin(d2r(a))))
    # 3 trous M3 (autotaraudeuses) dans le chant du toit pour la joue
    for uu in JOUE_SCREWS_U:
        c = c.cut(hole(1.25, (uu, (TOP_V[0] + TOP_V[1]) / 2), Y_JOUE[0] - 12, Y_JOUE[0] + 1))
    return c


JOUE_SCREWS_U = (4.0, 17.0, 30.0)


def BRIDE_SCREWS():
    u0, u1, v0, v1 = SERVO_BOX
    return [(u0 + 6.0, TOP_V[0] + 3.5), (u1 - 6.0, TOP_V[0] + 3.5), (u0 + 6.0, v0 - 4.3), (u1 - 6.0, v0 - 4.3)]


def BRIDE_BOSSES():
    u0, u1, v0, v1 = SERVO_BOX
    return [(u0 + 6.0, TOP_V[0], TOP_V[1] + 2.5), (u1 - 6.0, TOP_V[0], TOP_V[1] + 2.5),
            (u0 + 6.0, v0 - 8.3, v0 - 0.3), (u1 - 6.0, v0 - 8.3, v0 - 0.3)]


def bride_servo():
    """V2.2 : bride PLA 3 mm qui plaque le fond du servo (4 vis M3 x 12 dans les bossages du toit et du berceau).
    Le berceau et le toit s'arretent 0,2 mm avant le fond du servo : le serrage met le servo en appui (pas de jeu)."""
    u0, u1, v0, v1 = SERVO_BOX
    pts = [(u0 - 3.4, v0 - 8.3), (u1 + 3.4, v0 - 8.3), (u1 + 3.4, TOP_V[1] + 2.5), (u0 - 3.4, TOP_V[1] + 2.5)]
    b = slab(pts, Y_SERVO_BOT - T_BRIDE, Y_SERVO_BOT)
    b = b.edges('|Y').fillet(3.0)
    keep = [Point(*p).buffer(5.5) for p in BRIDE_SCREWS()] + [box2(-80, 80, v0 - 9, v0 + 1.5), box2(-80, 80, v1 - 1.5, 90)]
    b = b.cut(windows(pts, keep, Y_SERVO_BOT - T_BRIDE - 1, Y_SERVO_BOT + 1, wall=4.0, rmin=3.0))
    for p in BRIDE_SCREWS():
        b = b.cut(hole(1.7, p))
    return b


def vis_bride():
    v = None
    for p in BRIDE_SCREWS():
        y_h = Y_SERVO_BOT - T_BRIDE
        s = cyl_y(2.75, y_h - 3.0, y_h, p).union(cyl_y(1.45, y_h, y_h + 12.0, p))
        v = s if v is None else v.union(s)
    return v


def joue():
    """Joue exterieure : rail MGN7, roulement 625 du pignon, bout de l'axe de hanche, poteau vers la flasque interieure."""
    y0, y1 = Y_JOUE
    pts = [rail_pt(-7.0, RAIL_T[0] - 2), rail_pt(-7.0, RAIL_T[1] + 2), rail_pt(7.0, RAIL_T[1] + 2)] + disk(PIN_UV, 11.0) + \
          sum([disk(g_, 6.0) for g_ in _galets_uv()], []) + sum(_butees_pts(), []) + \
          disk(POST, 6.0) + [(JOUE_SCREWS_U[0] - 5, TOP_V[1]), (JOUE_SCREWS_U[-1] + 5, TOP_V[1]), (JOUE_SCREWS_U[-1] + 5, TOP_V[0])]
    j = slab(hull(pts), y0, y1)
    # poteau D8 jusqu'a la flasque interieure
    j = j.union(cyl_y(R_POST, Y_IN[1], y0 + 0.01, POST))
    j = j.cut(hole(1.7, POST))
    j = j.cut(cyl_y(3.0, y1 - 3.0, y1 + 1, POST))
    # V2.4 : douille laiton 10 x 1 du tourillon du pignon (serree, D9,9) ; languette de la glissiere venue de matiere
    j = j.cut(hole(SLV_B / 2 - 0.05, PIN_UV))     # V2.4e : bague PLA D11 emmanchee
    j = j.union(verrou())                                                      # V2.4f : verrou d'appui
    for b_ in _butees_pts():                                                   # V2.4b : butees du coulisseau
        j = j.union(slab(b_, Y_PL1 + 0.3, y0 + 0.01))
    # V2.4b : 4 galets : bossage D6 x 0,3 (appui de la bague interieure), trou M3 (oblong +-0,6 en n cote +n),
    # ecrou M3 prisonnier cote exterieur (poche oblongue aussi)
    for k_, g_ in enumerate(_galets_uv()):
        j = j.union(cyl_y(3.0, GAL['y0'] + GAL['w'], y0 + 0.01, g_))
        dn = GAL['reglage'] if k_ >= 2 else 0.0
        pts_ = [add(g_, mul(NV, -dn)), add(g_, mul(NV, dn))]
        for p_ in pts_:
            j = j.cut(hole(1.65, p_)).cut(_hexa(p_, 5.65, y1 - 2.4 - 0.6, y1 + 1))
        if dn > 0:
            j = j.cut(slab([add(pts_[0], mul(DV, -1.65)), add(pts_[1], mul(DV, -1.65)), add(pts_[1], mul(DV, 1.65)), add(pts_[0], mul(DV, 1.65))], y0 - 1, y1 + 1))
            j = j.cut(slab([add(pts_[0], mul(DV, -2.8)), add(pts_[1], mul(DV, -2.8)), add(pts_[1], mul(DV, 2.8)), add(pts_[0], mul(DV, 2.8))], y1 - 3.0, y1 + 1))
    for uu in JOUE_SCREWS_U:
        j = j.cut(hole(1.7, (uu, (TOP_V[0] + TOP_V[1]) / 2)))
    # allegements
    keep = [Point(*PIN_UV).buffer(14), Point(*POST).buffer(11)] + \
           [Point(uu, (TOP_V[0] + TOP_V[1]) / 2).buffer(7) for uu in JOUE_SCREWS_U] + [box2(-80, 80, TOP_V[0] - 6, 90)] + \
           [LineString([rail_pt(0, RAIL_T[0]), rail_pt(0, RAIL_T[1])]).buffer(8)] + [Point(*g_).buffer(7.5) for g_ in _galets_uv()]
    j = j.cut(windows(hull(pts), keep, y0 - 1, y1 + 1))
    return j


# ============================== POSES ==============================
BODIES = {
    # nom : (fonction, points de reference pour la pose)
    'femur': ('B', 'D'), 'rotor': ('B', 'P2'), 'relais': ('D', 'Q4'), 'tibia': ('D', 'G'), 'tarse': ('G', 'F'),
    'bielle_cA1': ('A', 'C1'), 'bielle_cA2': ('A', 'C2'), 'bielle_c2': ('P2', 'Q2'), 'bielle_ca': ('P3', 'Q3'),
    'bielle_cb_corps': ('Q4', 'Q5'), 'bielle_cb_tige': ('Q4', 'Q5'), 'ressort_cb': ('Q4', 'Q5'), 'pointe': ('G', 'F'), 'ressort_pied': ('G', 'F'), 'switch': ('G', 'F'), 'switch_D2F': ('G', 'F'), 'vis_pied': ('G', 'F'),
}


def pose_tf(name, i):
    """(angle en degres dans le plan (u -> v), centre de rotation uv, translation uv) de la pose au sol vers la pose i."""
    k1, k2 = BODIES[name]
    a0 = math.atan2(*sub(S[k2], S[k1])[::-1])
    a1 = math.atan2(*sub(P(i, k2), P(i, k1))[::-1])
    return math.degrees(a1 - a0), S[k1], sub(P(i, k1), S[k1])


def place(shape, name, i):
    if name in ('coulisseau', 'chariot_mobile'):
        dlt = sub(P(i, 'A'), S['A'])
        return shape.translate((dlt[0], 0, dlt[1]))
    ang, c, t = pose_tf(name, i)
    x, z = uv2x(c)
    # rotation dans le plan xz de u vers v (x vers z) = rotation de -ang autour de +y
    return shape.rotate((x, 0, z), (x, 1, z), -ang).translate((t[0], 0, t[1]))


def mirror_y(shape):
    return shape.mirror('XZ')


# ============================== VISSERIE DES ARTICULATIONS ==============================
# Chaque articulation : vis (tete d'un cote) qui traverse des douilles laiton et se visse dans la piece « ancre »
# (insert laiton a chaud, ecrou prisonnier ou filetage direct dans le PLA pour les M3). Les autres pieces tournent
# sur la douille, la vis serre la douille (pas les pieces), comme le genou de la 4C.
#   point : (diametre, plan cote tete (y de la face d'appui), sens de la tete (+1 = tete vers +y), y du bout de la vis, ancre)
def _sy(k, side):
    return slot(k)[1] if side > 0 else slot(k)[0]


JOINTS = {
    'A':  (4, _sy(3, -1), -1, Y_SL[1] - 0.5, 'coulisseau (ecrou M4 prisonnier)'),
    'C1': (4, _sy(4, +1), +1, slot(3)[0] + 0.5, 'femur (ecrou M4 prisonnier)'),
    'C2': (3, _sy(3, +1), +1, slot(2)[0] + 0.5, 'rotor (taraude M3)'),
    'P2': (3, _sy(1, -1), -1, slot(2)[1] - 0.5, 'rotor (taraude M3) ; tete basse'),
    'P3': (3, _sy(4, +1), +1, slot(2)[0] + 0.5, 'rotor (taraude M3)'),
    'Q2': (3, _sy(1, -1), -1, slot(2)[1] - 0.5, 'tibia (taraude M3)'),
    'Q3': (3, _sy(4, +1), +1, slot(1)[0] + 0.5, 'relais (taraude M3)'),
    'D':  (4, _sy(3, +1), +1, slot(1)[0] + 0.5, 'relais (ecrou M4 prisonnier)'),
    'G':  (4, _sy(2, +1), +1, slot(1)[0] + 0.5, 'tarse (ecrou M4 prisonnier)'),
    'Q4': (3, _sy(0, -1), -1, slot(1)[1] - 0.5, 'relais (taraude M3)'),
    'Q5': (3, _sy(0, -1), -1, slot(1)[1] - 0.5, 'tarse (taraude M3)'),
}
HEAD = {3: (2.75, 3.0), 4: (3.5, 4.0), 6: (5.0, 6.0)}     # vis CHC ISO 4762 : rayon, hauteur de tete


ANCHOR_SLOT = {'A': Y_SL, 'C1': slot(3), 'C2': slot(2), 'P2': slot(2), 'P3': slot(2), 'Q2': slot(2), 'Q3': slot(1),
               'D': slot(1), 'G': slot(1), 'Q4': slot(1), 'Q5': slot(1)}
# V2.2 : longueurs NORMALISEES ISO 4762 (en V2.1 : 18,5 et 25 calcules au plus juste) + rondelle PTFE 1 mm sous la tete
# quand la longueur normalisee depasse : le bout de vis affleure alors la face opposee de l'ancre.
VIS_L = {'A': 20, 'C1': 12, 'C2': 12, 'P2': 12, 'P3': 20, 'Q2': 12, 'Q3': 25, 'D': 20, 'G': 12, 'Q4': 12, 'Q5': 12}
HEAD_WASHER = {'A': 1.0, 'P3': 1.0, 'D': 1.0, 'C1': 1.5}
# V2.4e : vis a EPAULEMENT ISO 7379 D5 / M4 aux 3 articulations les plus chargees (A, C1, D : 6 a 16 MPa sur le PLA) ;
# les pieces mobiles tournent sur l'epaulement lisse, l'epaulement vient en butee sur la piece ancre (pas de serrage).
EPAUL = {'A': 14.0, 'C1': 8.0, 'D': 14.0}         # longueur d'epaulement
EPAUL_D, EPAUL_FIL, EPAUL_TETE = 5.0, 6.0, (4.0, 3.5)   # vis epaulee D5, filetage M4 x 6
# plans occupes par chaque articulation (5 = coulisseau) : rondelles PTFE 0,5 dans les jeux entre plans voisins,
# entretoise nylon quand des plans sont vides entre deux pieces (P3, Q3 : sinon la bielle glisse le long de la douille)
JOINT_PLANES = {'A': (3, 4, 5), 'C1': (3, 4), 'C2': (2, 3), 'P2': (1, 2), 'P3': (2, 4), 'Q2': (1, 2), 'Q3': (1, 4),
                'D': (1, 2, 3), 'G': (1, 2), 'Q4': (0, 1), 'Q5': (0, 1)}


def _plane(n):
    return Y_SL if n == 5 else slot(n)


def vis_geom(k):
    """(y face d'appui de la tete, y du bout) apres rondelle sous tete."""
    d, yf, sd, _, _ = JOINTS[k]
    yh = yf + sd * HEAD_WASHER.get(k, 0.0)
    if k in EPAUL:
        return yh, yh - sd * (EPAUL[k] + EPAUL_FIL)
    return yh, yh - sd * VIS_L[k]


def vis(k):
    d, yf, sd, _, _ = JOINTS[k]
    rh, hh = HEAD[d]
    yh, tip = vis_geom(k)
    if k in EPAUL:
        rh, hh = EPAUL_TETE
        ye = yh - sd * EPAUL[k]
        yt = ye - sd * EPAUL_FIL
        y_head = (yh, yh + hh) if sd > 0 else (yh - hh, yh)
        return cyl_y(rh, *y_head, S[k]).union(cyl_y(EPAUL_D / 2 - 0.02, min(yh, ye), max(yh, ye), S[k])).union(
            cyl_y(d / 2 - 0.05, min(ye, yt), max(ye, yt), S[k]))
    y_head = (yh, yh + hh) if sd > 0 else (yh - hh, yh)
    return cyl_y(rh, *y_head, S[k]).union(cyl_y(d / 2 - 0.05, min(yh, tip), max(yh, tip), S[k]))


def rondelles(k):
    """Rondelles PTFE (0,5 entre plans, 1,0 sous tete) et entretoises nylon de l'articulation k."""
    d, yf, sd, _, _ = JOINTS[k]
    ro = (EPAUL_D / 2 + 0.05) if k in EPAUL else d / 2 + 0.05   # V2.4e : rondelles PTFE directement sur la vis / l'epaulement
    out = []
    w = HEAD_WASHER.get(k)
    if w:
        rw = EPAUL_TETE[0] if k in EPAUL else HEAD[d][0]
        out.append(cyl_y(rw, min(yf, yf + sd * w), max(yf, yf + sd * w), S[k]).cut(hole(ro + 0.1, S[k])))
    pl = sorted(JOINT_PLANES[k])
    for a, b in zip(pl, pl[1:]):
        if b - a > 1 and k == 'P3':
            continue          # le femur passe a 0,1 mm de la douille P3 : pas d'entretoise ; la bielle ca est tenue en y par Q3
        y0, y1 = _plane(a)[1], _plane(b)[0]
        r_ext = 3.5 if b - a > 1 else (4.0 if d == 3 else 5.0)    # entretoise D7 / rondelle D8 (M3) ou D10 (M4)
        out.append(cyl_y(r_ext, y0, y1, S[k]).cut(hole(ro + 0.1, S[k])))
    r = out[0]
    for o in out[1:]:
        r = r.union(o)
    return r


def douille(k):
    """Douille laiton de la face d'appui (sous la tete / rondelle) a la face de l'ancre."""
    d, yf, sd, _, _ = JOINTS[k]
    ro = (SLV4 if d == 4 else SLV3) / 2
    a0, a1 = ANCHOR_SLOT[k]
    face = a1 if sd > 0 else a0
    return cyl_y(ro, min(yf, face), max(yf, face), S[k]).cut(hole(d / 2, S[k]))


def vis_hanche():
    """V2.4 : vis M8 x 35 ISO 4017 depuis l'interieur + rondelle PTFE M8 (1 mm) contre le moyeu ; bout affleurant le femur."""
    yr = Y_HUB[0] - HIP_BOLT['ron']
    y1 = yr + HIP_BOLT['L']
    import cadquery as _cq
    hx = _cq.Workplane('XZ').polygon(6, HIP_BOLT['s'] / math.cos(math.pi / 6)).extrude(HIP_BOLT['k']).translate((HX, yr, HZ))
    s = cyl_y(PIN_B / 2 - 0.02, yr, y1, (0, 0)).union(hx)
    return s.union(cyl_y(7.5, yr, Y_HUB[0] - 0.02, (0, 0)).cut(hole(4.1, (0, 0))))


def bagues_hanche():
    """V2.4e : 2 bagues PLA imprimees D11 / D8,3 (moyeu de coxa 14,5 + rotor 6), remplacables quand elles s'usent."""
    return cyl_y(SLV_B / 2, Y_HUB[0], Y_HUB[1], (0, 0)).union(cyl_y(SLV_B / 2, *slot(2), (0, 0))).cut(hole(R_BAGUE_I, (0, 0)))


# ============================== V2.2 : CONGES D'IMPRESSION ==============================
def _vives(s, exclure=None):
    """Aretes paralleles a y entre deux faces PLANES (coins vifs du contour), hors coutures de cylindres."""
    sol = s.val()
    out = []
    for e in s.edges('|Y').vals():
        if exclure is not None and exclure(e.Center()):
            continue
        fs = e.ancestors(sol, 'Face').Faces()
        if len(fs) == 2 and all(f.geomType() == 'PLANE' for f in fs):
            n0, n1 = fs[0].normalAt(), fs[1].normalAt()
            if abs(n0.dot(n1)) < 0.996:          # vrai coin (pas deux faces coplanaires)
                out.append(e)
    return out


def arrondi(s, rs=(1.0, 0.8, 0.6, 0.4), exclure=None):
    """Conges sur les coins vifs du contour (aretes perpendiculaires au plateau) ; essaie le plus grand rayon,
    puis arete par arete. Renvoie (solide, rayon, nb d'aretes arrondies / nb de coins vifs)."""
    ed = _vives(s, exclure)
    if not ed:
        return s, 0.0, (0, 0)
    for r in rs:
        try:
            out = cq.Workplane().add(s.val().fillet(r, ed))
            if out.val().isValid():
                return out, r, (len(ed), len(ed))
        except Exception:
            pass
    cur, ok = s, 0                               # arete par arete (rayon 0,6)
    for e in ed:
        try:
            tmp = cq.Workplane().add(cur.val().fillet(0.6, [e]))
            if tmp.val().isValid():
                cur, ok = tmp, ok + 1
        except Exception:
            pass
    return cur, 0.6, (ok, len(ed))


def chanfrein_contour(s, c=0.6):
    """V2.4f (esthetique) : chanfrein 0,6 sur le contour exterieur des 2 grandes faces (pas sur les alesages : la portee
    des vis reste de 6 mm)."""
    v = s.val()
    eds = []
    for f in v.Faces():
        if f.geomType() == 'PLANE' and abs(abs(f.normalAt().y) - 1) < 1e-6:
            eds += f.outerWire().Edges()
    for cc in (c, 0.4):
        try:
            out = v.chamfer(cc, None, eds)
            if out.isValid():
                return cq.Workplane().add(out)
        except Exception:
            pass
    return s


def pres_ecrou(c):
    """V2.4 : vrai pres d'une poche d'ecrou M4 (C1, D, G) : pas de conge (l'ecrou doit entrer dans l'hexagone)."""
    uv = (c.x - HX, c.z - HZ)
    return any(norm(sub(uv, S[k])) < 5.0 for k in NUT_JOINTS)
