import openpyxl, sys
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
rows = [
 # (famille, designation, norme / reference standard, qte par patte, ou, remarque)
 ('Vis CHC', 'M2 x 8', 'ISO 4762 (DIN 912) acier 8.8 ou inox A2', 2, 'Switch D2F -> tarse', 'Autotaraudage dans avant-trous D1,7 oblongs (reglage +-1 mm)'),
 ('Vis CHC', 'M2 x 16', 'ISO 4762', 1, 'Goupille de la pointe', 'Avec ecrou M2'),
 ('Vis CHC', 'M3 x 12', 'ISO 4762', 9, 'Articulations C2, P2, Q2, Q4, Q5 (5) + bride servo (4)', 'Articulations : ecrou M3 prisonnier cote bout (V2.4)'),
 ('Vis CHC', 'M3 x 16', 'ISO 4762', 4, 'Joue -> toit de la coxa (3) + butee ressort bielle cb (1)', 'Butee : avec ecrou M3'),
 ('Vis CHC', 'M3 x 20', 'ISO 4762', 1, 'Articulation P3', 'Rondelle PTFE 1 mm sous tete ; ecrou M3 prisonnier'),
 ('Vis CHC', 'M3 x 25', 'ISO 4762', 1, 'Articulation Q3', 'Entretoise nylon 13,5 ; ecrou M3 prisonnier'),
 ('Vis CHC', 'M4 x 12', 'ISO 4762', 1, 'Articulation G', 'Dans ecrou M4 prisonnier'),
 ('Vis a epaulement', 'D5 x 8 / M4', 'ISO 7379 (D5, filetage M4 x 6)', 1, 'Articulation C1 (effort 350 N en marche) + rondelles PTFE 1 + 0,5 sous tete', 'V2.4e : la bielle tourne sur l epaulement lisse, ecrou M4 prisonnier'),
 ('Vis a epaulement', 'D5 x 14 / M4', 'ISO 7379 (D5, filetage M4 x 6)', 2, 'Articulations A, D', 'V2.4e : epaulement lisse dans les pieces mobiles, ecrou M4 prisonnier'),
 ('Vis a tole', 'ST2,2 x 9,5', 'ISO 7049 (ou vis fournies avec le servo)', 4, 'Pattes du servo -> cadre coxa', 'Avant-trous D2,0'),
 ('Ecrou hexagonal', 'M4', 'ISO 4032 (DIN 934)', 4, 'Articulations A, C1, D, G (poches hexagonales 7,15 x 3,4)', 'V2.4 : remplacent les 3 inserts laiton M4'),
 ('Vis tete bombee', 'M3 x 10', 'ISO 7380', 4, 'Axes des 4 galets IMPRIMES (piece 20)', 'Ecrou M3 prisonnier cote exterieur de la joue ; graisse'),
 ('Ecrou hexagonal', 'M3', 'ISO 4032', 12, 'Articulations C2, P2, P3, Q2, Q3, Q4, Q5 + 4 galets + butee bielle cb', 'V2.4 : plus aucune vis vissee dans le PLA'),
 ('Ecrou hexagonal', 'M2', 'ISO 4032', 1, 'Goupille de la pointe', ''),
 ('Rondelle PTFE', '3,2 x 8 x 0,5', 'PTFE (V2.4e : directement sur la vis M3)', 5, 'Jeux entre plans C2, P2, Q2, Q4, Q5', 'Antifriction'),
 ('Rondelle PTFE', '4,3 x 10 x 0,5', 'PTFE (V2.4e : directement sur la vis M4)', 6, 'Jeux entre plans A (2), C1, D (2), G', 'Antifriction'),
 ('Rondelle PTFE', '3,2 x 5,5 x 1', 'PTFE / ISO 7089 3 (decoupee) ', 1, 'Sous tete P3', ''),
 ('Rondelle PTFE', '4,3 x 7 x 1', 'PTFE', 2, 'Sous tete A, D', ''),
 ('Entretoise nylon', 'D7 / D3,2 x 13,5', 'Entretoise nylon M3 15 mm recoupee, OU imprimee PLA D7 / D3,4 x 13,5', 1, 'Articulation Q3 (plans 2-3 vides)', ''),
 ('Vis H', 'M8 x 35', 'ISO 4014 (DIN 931, tige lisse 13 mm) acier 8.8', 1, 'Axe de hanche (remplace axe D8 + bague + vis M3)', 'Posee cote corps, vissee dans le femur (avant-trou D7) + frein filet faible'),
 ('Rondelle PTFE', '8,2 x 15 x 1', 'PTFE (rondelle M8)', 1, 'Sous la tete de la vis M8, contre le moyeu', 'Antifriction'),
 ('Rondelle PTFE', '8,2 x 14 x 0,5', 'PTFE (equiv. cale DIN 988 8x14x0,5)', 1, 'Entre pignon et joue', 'Antifriction'),
 ('Servo', 'MG996R', 'MG996R', 1, 'Coxa (berceau + bride)', 'Palonnier en croix FOURNI, bras recoupes a D14, emboite dans le pignon'),
 ('Micro-switch', 'Omron D2F (sans levier)', 'D2F-01 ou equivalent 12,8 x 6,5 x 5,8', 1, 'Pied', ''),
 ('Ressort compression', '0,6 x 7 x 10 (6 spires)', 'Boite inox 304 d Abdess (deja en stock)', 1, 'Rappel de la pointe du pied (lamage D7,4 du tarse, col D5,2)', '~2 N au repos, ~4 N pied appuye'),
 ('Ressort compression', 'De 8, fil 1,4, L0 28, ~16 N/mm', 'A ACHETER : aucun ressort de la boite ne convient (fil 0,7 max)', 1, 'Bielle cb (securite cheville, precharge 60 N)', 'Spires jointives ~14 mm ; course 9 -> 15,25 mm'),
 ('Graisse PTFE', 'tube 10 g ou spray PTFE sec', 'Graisse PTFE (type Super Lube) ', 1, 'Tige de la pointe, tige de la bielle cb, empreinte du pignon', 'Antifriction des glissements PLA sur PLA'),
 ('Fil', 'AWG28 silicone, 2 x 25 cm', '', 1, 'Switch -> coxa (oeillets)', ''),
]
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'BOM visserie patte'
hdr = ['Famille', 'Designation', 'Norme / reference standard', 'Qte / patte', 'Qte robot (x6)', 'Emplacement', 'Remarque']
ws.append(hdr)
for r in rows:
    ws.append([r[0], r[1], r[2], r[3], f'=D{ws.max_row + 1}*6', r[4], r[5]])
fill = PatternFill('solid', fgColor='6F3FA0'); thin = Side(style='thin', color='BBBBBB')
for c in ws[1]:
    c.font = Font(bold=True, color='FFFFFF'); c.fill = fill; c.alignment = Alignment(vertical='center', wrap_text=True)
for row in ws.iter_rows(min_row=1):
    for c in row:
        c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
        if c.row > 1:
            c.alignment = Alignment(vertical='center', wrap_text=True)
for col, w in zip('ABCDEFG', (20, 30, 40, 11, 13, 44, 44)):
    ws.column_dimensions[col].width = w
for i in range(2, ws.max_row + 1):
    ws.row_dimensions[i].height = 30
ws.freeze_panes = 'A2'
wb.save(sys.argv[1])
print(len(rows))
