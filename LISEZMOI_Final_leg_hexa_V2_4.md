# Final_leg_hexa — patte Yoon V2.4f (02/12/2026 : verrou d'appui, galets PLA, plus de douilles laiton) — base V2.4d (01/12/2026 : tout PLA sauf visserie et antifriction, galets, écrous partout, pointe Ø4,8)

Base : V2.3. Même cinématique, mêmes 61 positions vérifiées. Patte DROITE de référence, GAUCHE = miroir. Unités : mm.
Ouvrir : `1_assemblages/Final_leg_hexa_DROITE_V2_4_code_couleur_au_sol.step` (code couleur + transparence), `Final_leg_hexa_DROITE_au_sol.step` (couleurs), `_achats_en_vert.step` (pièces à acheter en vert) ou `_meca.step` (pour les contraintes SolidWorks).

## V2.4f (02/12/2026)
| Demande | Fait |
|---|---|
| Pas de tubes laiton | Douilles Ø4/Ø5 supprimées : les vis M3 tournent directement dans le PLA (trous Ø3,3, pression 1 à 4 MPa). Hanche et pignon : **bagues PLA imprimées** Ø11 / Ø8,3 (pièces 18 et 19, 100 % de remplissage), à réimprimer quand elles s'usent. |
| Articulations très chargées A, C1, D | **Vis à épaulement Ø5, filetage M4 × 6** (épaulement 14 / 8 / 14) : les pièces tournent sur la partie lisse, l'épaulement bute sur la pièce qui tient l'écrou (pas de serrage). |
| Solidité de la glissière | Défaut V2.4b : au sol l'effort du pied (160 N, 350 N en marche) crée un couple de basculement de 2 à 4 N·m que les galets ne tiennent pas. **Verrou d'appui** venu de matière sur la joue : sur la fin de la descente le coulisseau entre dans une mâchoire (entrée en escalier pour le centrer, jeu 0,15). Au sol, c'est elle qui tient l'effort (12 MPa en marche, 11 mm d'engagement), pas les galets. Pas de frottement sous charge (le coulisseau est immobile au sol). |
| Pas de roulements | **Galets imprimés PLA** Ø10 × 4 (pièce 20) sur les vis M3 × 10, avec graisse : ils ne guident que pendant la levée (patte en l'air). |
| Hanche | Vis **M8 × 35 ISO 4014** (tige lisse) : la bague tourne sur la partie lisse. Point à surveiller (pression estimée large ~30 MPa en marche) : vérifier le jeu après 30 min de marche, garder des bagues de rechange. |
| Esthétique / démo | Chanfreins 0,6 sur les bielles. Fichier **`_demo_2couleurs_`** : imprime la mécanique (coulisseau, pignon, galets, bielles, rotor, relais) dans une 2e couleur (orange) et la structure en bleu, pour qu'on voie la cinématique pendant la démo. |
| Impression (Bambu, 15 %) | 15 % OK pour les pièces peu chargées. **Coxa, joue (verrou), fémur, coulisseau, bielle cA1, pignon : 4 parois + 40 %.** Bagues et galets : 100 %. |
| Vérifs | 0 collision sur 61 positions ; robot ~2,2 kg, 7,3 N par pied ; dents du pignon 25 MPa au calage ; pointe 12 MPa ; détail dans `verif_solidite_v24.json`. |

## Ce qui change (V2.4 → V2.4d)

| Demande | Fait |
|---|---|
| Plus rien à acheter sauf vis et antifriction | Supprimés : rail + chariot MGN9, arbre Ø5, accouplement 25T, roulement 625, axe Ø8, bague d'arrêt, 3 inserts M4, vis sans tête. |
| Glissière (V2.4b) | **4 galets 623ZZ** (3 × 10 × 4) sur vis M3 × 10 ISO 7380 fixées dans la joue (écrou prisonnier côté extérieur), roulant de part et d'autre d'une **nervure** du coulisseau (6 mm). Les 2 galets côté pignon sont sur **trous oblongs ±0,6** : on les serre contre la nervure au montage (jeu zéro). Frottement de roulement ~0,005. |
| Butées (V2.4b) | 2 butées venues de matière sur la joue, dans l'axe de la nervure : le coulisseau les touche **1,5 mm après la course normale** (vérifié). Limiter aussi l'angle du servo dans le code. Limiteur de couple non retenu : il faudrait ~400 N de serrage (roulement du servo), et les dents PLA tiennent la force maxi du servo (22 MPa pour ~50). |
| Pignon | **Pièce 17 d'un seul bloc** : fût Ø16 qui s'emboîte sur le **palonnier en croix fourni avec le MG996R** (bras recoupés à Ø14), denture m1,5 Z14, tourillon Ø8 dans une douille laiton 10 × 1 (L 6) de la joue. Rondelle PTFE 0,5 entre pignon et joue. Imprimer debout, empreinte en bas. |
| Axe de hanche | **Vis M8 × 35 ISO 4017** posée côté corps, tête contre le moyeu (rondelle PTFE 1 mm), vissée dans le fémur (avant-trou Ø7, se taraude dans le PLA, frein filet faible). Tourne dans les 2 douilles laiton Ø10 existantes. |
| Vis + écrous partout (V2.4b) | Les 10 articulations : **écrou ISO 4032 prisonnier** (M4 : C1, D, G ; M3 : C2, P2, P3, Q2, Q3, Q4, Q5) dans une poche hexagonale côté bout de vis, enfoncé pour que la vis traverse tout l'écrou. Parois ≥ 1,2 mm. Plus aucune vis vissée dans le PLA. Entretoises : rondelles PTFE entre tous les plans + entretoise nylon à Q3. |
| Coxa trop grande | Option « compacte, même cinématique » : joue rapprochée de 3,5 mm (plus de rail), toit 4,5 → 3 mm, plancher 5 → 3,5 mm + fenêtre. **Coxa −19 % de matière (51 → 41 cm³), 5,5 mm moins large.** Servo à la même place, toujours fermé sur 5 faces + bride. Imprimer 4 parois, 40 % remplissage. |
| Switch | Capot et son ressort **supprimés** : le switch reste apparent, tenu par ses 2 vis M2 × 8. |
| Bielle à ressort | Tube allongé de 5 mm (la tige est guidée sur 11,75 mm au lieu de 6,75), jeu radial 0,4, **tétons de centrage du ressort** au fond du tube et au bout de la tige. |
| Pied (V2.4d) | **Tige de la pointe Ø4,8 sur toute sa longueur** : le ressort s'enfile par le haut, pointe d'une seule pièce. Alésage du tarse Ø5,4 (jeu 0,3). Appuis du ressort : en haut couronne Ø5,4–7,4 au fond du lamage (tout le fil porte), en bas épaulement de la bille Ø12, goupille M2 rapprochée de l'axe (méplat 1 mm). **Montage : ressort sur la tige → tige dans le tarse par le bas → goupille M2 × 16 + écrou → switch + 2 vis M2 × 8.** |
| Pied (V2.4b) | Alésage 8,2 → 8,4. **Tête de pointe dégagée** : 4 mm entre la bille et le tarse même pointe enfoncée (la pointe ne bouge pas, c'est le bout du tarse qui recule). **Ressort de rappel 0,6 × 7 × 10** (ta boîte inox) dans un lamage Ø7,4, autour d'un col Ø5,2 de la pointe. La course de 1,5 mm est arrêtée par la goupille M2 (le switch n'est jamais écrasé). Goupille remontée de 3 mm. |
| Antifriction | Rondelles PTFE entre tous les plans qui tournent, douilles laiton à toutes les articulations, rondelle PTFE pignon/joue et sous la tête M8, galets 623 sur la glissière, graisse PTFE pour la pointe et la tige de bielle. |
| Ressorts | Dessinés avec spires d'extrémité rapprochées et meulées (bouts plats, ils s'appuient, ne s'accrochent pas). Bielle cb : **à acheter** De 8 / fil 1,4 / L0 28 (60 N de précharge, rien dans la boîte ne convient). |
| Code couleur | Bleu = toutes les pièces PLA (fichier `_code_couleur_`), vert = antifriction à acheter, gris = vis/écrous, noir = servo/palonnier/switch. Coxa, joue, bride, fémur, tarse et tube de bielle à 35 % d'opacité. |

## Vérifications
- **0 collision** entre toutes les pièces (vis, écrous, rondelles, douilles, ressorts compris) sur les 61 positions.
- Engrènement inchangé depuis V2.3 (même profil, même entraxe).

## SolidWorks
1. Ouvrir `Final_leg_hexa_DROITE_meca.step`.
2. Lancer la macro `mates_v24.bas` (16 pivots + nervure tangente à un galet), puis `transp_v24.bas`.
3. Contrainte mécanique **Pignon-crémaillère** à la main : diamètre primitif **21 mm**. Puis le moteur linéaire sur le coulisseau, comme en V2.2.

## Achats (en plus des vis)
Écrous M4 (×4) et M3 (×12), 4 roulements 623ZZ, douilles laiton (tubes 4, 5 et 10 mm), rondelles PTFE, graisse PTFE, ressort de bielle (le ressort du pied est dans ta boîte), switch D2F. Le détail est dans `BOM_visserie_Final_leg_hexa_V2_4.xlsx`.
