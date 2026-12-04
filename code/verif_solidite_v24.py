"""V2.4e : verification de solidite de la patte tout PLA (sans douilles laiton). Calculs analytiques, cas MARCHE (x2 dynamique)
et BLOCAGE du servo (pire cas, couple de calage 1,08 N.m)."""
import json, math, sys
import yoon_v21_cad as Y
G = 9.81
MJ = sys.argv[1] if len(sys.argv) > 1 else 'out_v24d/masses_et_conges.json'
pla = json.load(open(MJ))['masses_g_PLA_plein']
m_print = sum(v for k, v in pla.items() if 'GAUCHE' not in k) * 0.55        # Abdess : Bambu Lab 15 % de remplissage (pieces chargees 4 parois 40 %)
HW = {'servo MG996R': 55, 'vis + ecrous': 20, 'ressorts': 3, 'switch': 1, 'rondelles PTFE': 2}
m_leg = m_print + sum(HW.values())
m_leg_4c = 55 + 30 * 0.8 + 19.7 * 0.8 + 2 + 3.2 + 15 + 10
M_ROBOT = 2000.0 + 6 * (m_leg - m_leg_4c)
FZ = M_ROBOT * 1e-3 * G / 3
R = {'masse_patte_g': round(m_leg), 'robot_calcul_g': round(M_ROBOT), 'charge_pied_tripode_N': round(FZ, 1)}
F = json.load(open('source_cinematique/v21_E0.15_s1_frames.json'))
s = FZ / 6.5
stall_k = Y.R_PIN / F['rp']
base = {'cA1': (-126.7, -276.4, -511.4), 'cA2': (-15.9, -28.4, -52.6), 'c2': (19.6, 57.5, 106.5), 'ca': (-1.4, -12.7, -23.4), 'cb': (-2.2, -37.4, -69.1)}
L = {n: (abs(b * s), abs(c / stall_k)) for n, (a, b, c) in base.items()}          # (marche x2, blocage)
FZ2 = 2 * FZ
L['sol'] = (FZ2, FZ2)
def sm(*n):
    return tuple(sum(L[x][i] for x in n) for i in (0, 1))
# effort transmis a chaque articulation (borne : somme des modules des efforts qui y arrivent)
J = {'A': sm('cA1', 'cA2'), 'C1': L['cA1'], 'C2': L['cA2'], 'P2': L['c2'], 'P3': L['ca'], 'Q2': L['c2'], 'Q3': L['ca'],
     'Q4': L['cb'], 'Q5': L['cb'], 'G': sm('cb', 'sol'), 'D': sm('c2', 'cb', 'sol')}
J['B'] = tuple(J['D'][i] + L['cA1'][i] for i in (0, 1))
# pieces a chaque articulation : (piece, epaisseur portante, rayon de l'oeil)
T = 6.0
P = {'A': [('coulisseau', T, 6.0), ('bielle_cA1', T, Y.R_CPL4), ('bielle_cA2', T, Y.R_CPL4)],
     'C1': [('bielle_cA1', T, Y.R_CPL4), ('femur', T, Y.R_BONE)], 'C2': [('bielle_cA2', T, Y.R_CPL), ('rotor', T, Y.R_ARM)],
     'P2': [('bielle_c2', T, Y.R_CPL), ('rotor', T, Y.R_ARM)], 'P3': [('rotor', T, Y.R_ARM), ('bielle_ca', T, Y.R_CPL)],
     'Q2': [('bielle_c2', T, Y.R_CPL), ('tibia', T, Y.R_ARM)], 'Q3': [('relais', T, Y.R_ARM), ('bielle_ca', T, Y.R_CPL)],
     'Q4': [('bielle_cb', T, Y.R_CPL), ('relais', T, Y.R_ARM)], 'Q5': [('bielle_cb', T, Y.R_CPL), ('tarse', T, Y.R_BONE)],
     'D': [('relais', T, Y.R_BONE), ('tibia', T, Y.R_BONE), ('femur', T, Y.R_BONE)], 'G': [('tarse', T, Y.R_BONE), ('tibia', T, Y.R_BONE)]}
P_USURE, P_ADM, TEAR_ADM = 5.0, 25.0, 15.0     # MPa : usure PLA/acier graisse ; matage admissible ; arrachement de l'oeil (couches)
rows, alerts = [], []
for k, parts in P.items():
    d = Y.EPAUL_D if k in Y.EPAUL else Y.PINS[k]
    fw, fs = J[k]
    for (n, t, re) in parts:
        pw, ps = fw / (d * t), fs / (d * t)
        rh = Y.bore(k)
        ta = max(0.3, re - rh)
        tw, ts = fw / (2 * ta * t), fs / (2 * ta * t)
        r = dict(art=k, piece=n, vis=f'M{d}', F_marche_N=round(fw), F_blocage_N=round(fs), p_marche_MPa=round(pw, 1), p_blocage_MPa=round(ps, 1),
                 paroi_mm=round(ta, 2), arrach_blocage_MPa=round(ts, 1))
        rows.append(r)
        if pw > P_USURE: alerts.append(f'{k}/{n} : pression marche {pw:.1f} MPa > {P_USURE} (usure)')
        if ps > P_ADM: alerts.append(f'{k}/{n} : matage blocage {ps:.1f} MPa > {P_ADM}')
        if ts > TEAR_ADM: alerts.append(f'{k}/{n} : arrachement oeil blocage {ts:.1f} MPa > {TEAR_ADM}')
R['articulations'] = rows
# vis : cisaillement simple (section du noyau)
AS = {3: 5.03, 4: 8.78}
R['vis_cisaillement_blocage_MPa'] = {k: round(J[k][1] / AS[Y.PINS[k]]) for k in P}
R['vis_limite_cisaillement_8.8_MPa'] = 380
# hanche : bague PLA D11 / D8,3, moyeu 14,5 de portee, porte-a-faux jusqu'au milieu du femur
lev = (sum(Y.slot(3)) / 2) - Y.Y_HUB[1]
Lh = Y.Y_HUB[1] - Y.Y_HUB[0]
def p_hub(Fx):
    return (6 * Fx * lev / Lh ** 2 + Fx / Lh) / 8.0
R['hanche_bague_PLA'] = {'portee_mm': round(Lh, 1), 'porte_a_faux_mm': round(lev, 1), 'p_marche_MPa': round(p_hub(J['B'][0]), 1),
                         'p_blocage_MPa': round(p_hub(J['B'][1]), 1), 'vis_M8_flexion_blocage_MPa': round(J['B'][1] * lev / (math.pi * 6.47 ** 3 / 32))}
if p_hub(J['B'][0]) > P_USURE: alerts.append(f"hanche : pression marche {p_hub(J['B'][0]):.1f} MPa > {P_USURE}")
# pignon PLA m1,5 Z14 (Lewis, largeur de denture 10)
Ft = 1.08 / (Y.R_PIN / 1000)
b = 10.0
R['pignon_PLA_Lewis'] = {'Ft_blocage_N': round(Ft), 'contrainte_MPa': round(Ft / (b * Y.M_GEAR * 0.277), 1), 'limite_PLA_MPa': 50,
                         'note': "au sol l'effort du pied passe par le verrou (cA1 perpendiculaire au rail), pas par les dents"}
# verrou d'appui : effort n de cA1 applique a y 19,5, repris par les 2 parois de la machoire (bas de plaque y 23 / haut des dents y 33)
Fa = L['cA1']
yF = sum(Y.slot(4)) / 2
ya, yb = Y.Y_SL[0], Y.Y_RACK[1]
R2 = [f * (ya - yF) / (yb - ya) for f in Fa]
R1 = [f + r2 for f, r2 in zip(Fa, R2)]
eng = Y.COUL_T[1] - (Y.VERROU['t0_moins'] + 2.1)
band = 3.0                                      # bande de contact apres basculement (jeu 0,15)
R['verrou_appui'] = {'engagement_mm': round(eng, 1), 'R1_paroi_basse_marche_N': round(R1[0]), 'R2_paroi_haute_marche_N': round(R2[0]),
                     'pression_marche_MPa': round(R1[0] / (band * eng), 1), 'limite_PLA_compression_MPa': 50,
                     'paroi_n_mm': round(Y.NERV[0] - Y.VERROU['jeu'] - Y.VERROU['n_ext'][0], 1)}
if R1[0] / (band * eng) > 35: alerts.append('verrou : pression de contact elevee')
# pointe D4,8 : effort lateral mu 0,5 x charge dynamique au bout de la bille
d = Y.foot_dims()
lev_p = d['L'] - d['sleeve_end']
Flat = 0.5 * FZ2
sig = Flat * lev_p / (math.pi * Y.D_PLUNGER ** 3 / 32)
R['pointe_D4.8'] = {'bras_mm': round(lev_p, 1), 'F_laterale_N': round(Flat, 1), 'flexion_MPa': round(sig, 1), 'limite_couches_MPa': 25,
                    'goupille_M2_matage_MPa': round(FZ2 / (2.0 * 2 * math.sqrt(2.4 ** 2 - 1.4 ** 2)), 1)}
if sig > 15: alerts.append(f'pointe : flexion {sig:.1f} MPa')
R['alertes'] = alerts
json.dump(R, open('verif_solidite_v24.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in R.items() if k != 'articulations'}, indent=1, ensure_ascii=False))
for r in rows: print(r)
