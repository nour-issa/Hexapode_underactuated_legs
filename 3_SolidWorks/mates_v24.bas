Attribute VB_Name = "mates_v24"
' Final_leg_hexa V2.4 : contraintes du mecanisme (assemblage ouvert = Final_leg_hexa_DROITE_meca.step)
' 1) dissout le sous-assemblage, fixe "fixe" ; 2) plan de dessus de chaque corps = celui de fixe ;
' 3) 16 pivots (faces cylindriques trouvees par la geometrie) ; 4) glissiere (nervure tangente a un galet 623) ;
' 5) cremaillere-pignon (essai API) ; 6) enregistre en SLDASM dans 3_SolidWorks.
Option Explicit
Dim lg As Object, swApp As Object, asm As Object, mu As Object
Const D = "C:\Users\PC HP\Documents\Mecatronic Project\01_CAO\12_Final_leg_hexa_V2_4\3_SolidWorks\"
Function BaseN(ByVal s As String) As String
    Dim i As Long
    i = InStr(s, "^")
    If i > 0 Then s = Left(s, i - 1)
    i = InStr(s, ".")
    If i > 0 Then s = Left(s, i - 1)
    i = InStrRev(s, "-")
    If i > 0 Then If IsNumeric(Mid(s, i + 1)) Then s = Left(s, i - 1)
    BaseN = s
End Function
Function NKids(ByVal c As Object) As Long
    Dim k As Variant: k = c.GetChildren
    If IsEmpty(k) Then NKids = 0 Else NKids = UBound(k) + 1
End Function
Function Desc(ByVal c As Object, ByVal nm As String) As Object
    Dim k As Variant, ch As Variant, r As Object, s As String
    If c Is Nothing Then Exit Function
    ch = c.GetChildren
    If IsEmpty(ch) Then Exit Function
    For Each k In ch
        s = Mid(k.Name2, InStrRev(k.Name2, "/") + 1)
        If NKids(k) = 0 Then
            If BaseN(s) = nm Then Set Desc = k: Exit Function
        Else
            Set r = Desc(k, nm)
            If Not r Is Nothing Then Set Desc = r: Exit Function
        End If
    Next
End Function
Function Top(ByVal nm As String) As Object
    Dim c As Variant
    For Each c In asm.GetComponents(True)
        If BaseN(c.Name2) = nm Then Set Top = c: Exit Function
    Next
End Function
Sub Leaves(ByVal c As Object, acc As Collection)
    Dim ch As Variant, k As Variant
    ch = c.GetChildren
    If IsEmpty(ch) Then acc.Add c: Exit Sub
    If UBound(ch) < 0 Then acc.Add c: Exit Sub
    For Each k In ch
        Leaves k, acc
    Next
End Sub
Function Loc(ByVal leaf As Object, ByVal x As Double, ByVal y As Double, ByVal z As Double, ByVal isVec As Boolean) As Variant
    Loc = Array(x, y, z)
End Function
Function FindCyl(ByVal c As Object, ByVal x As Double, ByVal z As Double, ByVal tag As String) As Object
    Dim acc As Collection, lf As Variant, bods As Variant, b As Variant, f As Object, s As Object, p As Variant
    Dim q As Variant, ay As Variant, dd As Double, best As Object, bd As Double, br As Double, w0 As Double, w1 As Double, w2 As Double, dt As Double
    bd = 0.0001
    If c Is Nothing Then lg.WriteLine tag & " : COMPOSANT ABSENT": Exit Function
    Set acc = New Collection: Leaves c, acc
    For Each lf In acc
        bods = lf.GetBodies2(0)
        If Not IsEmpty(bods) Then
            q = Loc(lf, x, 0, z, False): ay = Loc(lf, 0, 1, 0, True)
            For Each b In bods
                Set f = b.GetFirstFace
                Do While Not f Is Nothing
                    Set s = f.GetSurface
                    If s.IsCylinder Then
                        p = s.CylinderParams
                        If Abs(p(3) * ay(0) + p(4) * ay(1) + p(5) * ay(2)) > 0.999 Then
                            w0 = q(0) - p(0): w1 = q(1) - p(1): w2 = q(2) - p(2)
                            dt = w0 * p(3) + w1 * p(4) + w2 * p(5)
                            w0 = w0 - dt * p(3): w1 = w1 - dt * p(4): w2 = w2 - dt * p(5)
                            dd = Sqr(w0 * w0 + w1 * w1 + w2 * w2)
                            If dd < bd Or (dd < 0.0001 And p(6) > br) Then bd = dd: br = p(6): Set best = f
                        End If
                    End If
                    Set f = f.GetNextFace
                Loop
            Next
        End If
    Next
    lg.WriteLine tag & " : " & IIf(best Is Nothing, "AUCUN CYLINDRE", "r = " & Format(br * 1000, "0.00") & " mm")
    Set FindCyl = best
End Function
Function FindPlane(ByVal c As Object, ByVal nx As Double, ByVal nz As Double, ByVal ax As Double, ByVal az As Double, ByVal off As Double, ByVal tag As String) As Object
    Dim acc As Collection, lf As Variant, bods As Variant, b As Variant, f As Object, s As Object, p As Variant, o As Double, q As Variant, n As Variant
    If c Is Nothing Then lg.WriteLine tag & " : COMPOSANT ABSENT": Exit Function
    Set acc = New Collection: Leaves c, acc
    For Each lf In acc
        bods = lf.GetBodies2(0)
        If Not IsEmpty(bods) Then
            q = Loc(lf, ax, 0, az, False): n = Loc(lf, nx, 0, nz, True)
            For Each b In bods
                Set f = b.GetFirstFace
                Do While Not f Is Nothing
                    Set s = f.GetSurface
                    If s.IsPlane Then
                        p = s.PlaneParams
                        If Abs(p(0) * n(0) + p(1) * n(1) + p(2) * n(2)) > 0.999 Then
                            o = (p(3) - q(0)) * n(0) + (p(4) - q(1)) * n(1) + (p(5) - q(2)) * n(2)
                            If Abs(o - off) < 0.00005 Then lg.WriteLine tag & " : plan a " & Format(o * 1000, "0.00") & " mm": Set FindPlane = f: Exit Function
                        End If
                    End If
                    Set f = f.GetNextFace
                Loop
            Next
        End If
    Next
    lg.WriteLine tag & " : PLAN ABSENT"
End Function
Function FindPlane3(ByVal c As Object, ByVal nx As Double, ByVal ny As Double, ByVal nz As Double, ByVal ax As Double, ByVal az As Double, ByVal off As Double, ByVal tag As String) As Object
    Dim acc As Collection, lf As Variant, bods As Variant, b As Variant, f As Object, s As Object, p As Variant, o As Double
    If c Is Nothing Then lg.WriteLine tag & " : COMPOSANT ABSENT": Exit Function
    Set acc = New Collection: Leaves c, acc
    For Each lf In acc
        bods = lf.GetBodies2(0)
        If Not IsEmpty(bods) Then
            For Each b In bods
                Set f = b.GetFirstFace
                Do While Not f Is Nothing
                    Set s = f.GetSurface
                    If s.IsPlane Then
                        p = s.PlaneParams
                        If Abs(p(0) * nx + p(1) * ny + p(2) * nz) > 0.999 Then
                            o = (p(3) - ax) * nx + p(4) * ny + (p(5) - az) * nz
                            If Abs(o - off) < 0.00005 Then lg.WriteLine tag & " : plan a " & Format(o * 1000, "0.000") & " mm": Set FindPlane3 = f: Exit Function
                        End If
                    End If
                    Set f = f.GetNextFace
                Loop
            Next
        End If
    Next
    lg.WriteLine tag & " : PLAN ABSENT"
End Function
Function Mate2(ByVal f1 As Object, ByVal f2 As Object, ByVal typ As Long, ByVal dist As Double, ByVal nm As String) As Object
    Dim sd As Object, er As Long, m As Object
    If f1 Is Nothing Or f2 Is Nothing Then lg.WriteLine nm & " ECHEC entite absente": Exit Function
    asm.ClearSelection2 True
    Set sd = asm.SelectionManager.CreateSelectData
    sd.Mark = 1
    f1.Select4 True, sd: f2.Select4 True, sd
    Set m = asm.AddMate5(typ, 2, False, dist, dist, dist, 1, 1, 0, 0, 0, False, False, 0, er)
    If m Is Nothing Then lg.WriteLine nm & " ECHEC err " & er Else lg.WriteLine nm & " OK"
    asm.ClearSelection2 True
    Set Mate2 = m
End Function
Sub Conc(ByVal f1 As Object, ByVal f2 As Object, ByVal nm As String)
    Dim m As Object: Set m = Mate2(f1, f2, 1, 0, nm)
End Sub
Function TopPlane(ByVal c As Object) As Object
    Dim f As Object, k As Integer
    Set f = c.FirstFeature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "RefPlane" Then
            k = k + 1
            If k = 2 Then Set TopPlane = f: Exit Function
        End If
        Set f = f.GetNextFeature
    Loop
End Function
Sub main()
    Dim comps As Variant, c As Variant, fixe As Object, er As Long, wr As Long, m As Object, sd As Object
    Set swApp = Application.SldWorks
    Set mu = swApp.GetMathUtility
    Dim fso As Object: Set fso = CreateObject("Scripting.FileSystemObject")
    Set lg = fso.CreateTextFile(D & "log_mates_v24.txt", True)
    Set asm = swApp.ActiveDoc
    comps = asm.GetComponents(True)
    If UBound(comps) = 0 Then
        asm.ClearSelection2 True
        comps(0).Select4 False, Nothing, False
        asm.DissolveSubAssembly
        asm.ClearSelection2 True
    End If
    Set fixe = Top("fixe")
    lg.WriteLine "fixe : " & (Not fixe Is Nothing)
    If fixe Is Nothing Then
        For Each c In asm.GetComponents(True): lg.WriteLine "top " & c.Name2 & " -> " & BaseN(c.Name2): Next
        lg.Close: Exit Sub
    End If
    For Each c In asm.GetComponents(True)
        lg.WriteLine "composant " & c.Name2
        asm.ClearSelection2 True
        c.Select4 False, Nothing, False
        If c.Name2 = fixe.Name2 Then asm.FixComponent Else asm.UnfixComponent
    Next
    asm.ClearSelection2 True
    Dim pf As Object: Set pf = TopPlane(fixe)
    For Each c In asm.GetComponents(True)
        If c.Name2 <> fixe.Name2 Then
            asm.ClearSelection2 True
            Set sd = asm.SelectionManager.CreateSelectData
            pf.Select2 True, 1: TopPlane(c).Select2 True, 1
            Set m = asm.AddMate5(0, 2, False, 0, 0, 0, 1, 1, 0, 0, 0, False, False, 0, er)
            lg.WriteLine "plan " & c.Name2 & IIf(m Is Nothing, " ECHEC", " OK")
        End If
    Next
    Conc FindCyl(Top("coulisseau_m"), 0.0319800, -0.0032600, "A coulisseau"), FindCyl(Top("bielle_cA1_m"), 0.0319800, -0.0032600, "A bielle_cA1"), "A: coulisseau / bielle_cA1"
    Conc FindCyl(Top("coulisseau_m"), 0.0319800, -0.0032600, "A coulisseau"), FindCyl(Top("bielle_cA2_m"), 0.0319800, -0.0032600, "A bielle_cA2"), "A: coulisseau / bielle_cA2"
    Conc FindCyl(Top("femur_m"), 0.0590000, -0.0012400, "C1 femur"), FindCyl(Top("bielle_cA1_m"), 0.0590000, -0.0012400, "C1 bielle_cA1"), "C1: femur / bielle_cA1"
    Conc FindCyl(Top("rotor_m"), 0.0499300, -0.0230200, "C2 rotor"), FindCyl(Top("bielle_cA2_m"), 0.0499300, -0.0230200, "C2 bielle_cA2"), "C2: rotor / bielle_cA2"
    Conc FindCyl(Top("rotor_m"), 0.0610400, -0.0028900, "P2 rotor"), FindCyl(Top("bielle_c2_m"), 0.0610400, -0.0028900, "P2 bielle_c2"), "P2: rotor / bielle_c2"
    Conc FindCyl(Top("tibia_m"), 0.1324000, -0.0255700, "Q2 tibia"), FindCyl(Top("bielle_c2_m"), 0.1324000, -0.0255700, "Q2 bielle_c2"), "Q2: tibia / bielle_c2"
    Conc FindCyl(Top("rotor_m"), 0.0573500, -0.0194200, "P3 rotor"), FindCyl(Top("bielle_ca_m"), 0.0573500, -0.0194200, "P3 bielle_ca"), "P3: rotor / bielle_ca"
    Conc FindCyl(Top("relais_m"), 0.1601000, -0.0086100, "Q3 relais"), FindCyl(Top("bielle_ca_m"), 0.1601000, -0.0086100, "Q3 bielle_ca"), "Q3: relais / bielle_ca"
    Conc FindCyl(Top("relais_m"), 0.1504600, -0.0187400, "D relais"), FindCyl(Top("femur_m"), 0.1504600, -0.0187400, "D femur"), "D: relais / femur"
    Conc FindCyl(Top("relais_m"), 0.1504600, -0.0187400, "D relais"), FindCyl(Top("tibia_m"), 0.1504600, -0.0187400, "D tibia"), "D: relais / tibia"
    Conc FindCyl(Top("tarse_m"), 0.1848000, -0.0656200, "G tarse"), FindCyl(Top("tibia_m"), 0.1848000, -0.0656200, "G tibia"), "G: tarse / tibia"
    Conc FindCyl(Top("relais_m"), 0.1510200, -0.0107600, "Q4 relais"), FindCyl(Top("bielle_cb_m"), 0.1510200, -0.0107600, "Q4 bielle_cb_corps"), "Q4: relais / bielle_cb_corps"
    Conc FindCyl(Top("tarse_m"), 0.1987700, -0.0652700, "Q5 tarse"), FindCyl(Top("bielle_cb_m"), 0.1987700, -0.0652700, "Q5 bielle_cb_tige"), "Q5: tarse / bielle_cb_tige"
    Conc FindCyl(Top("fixe"), 0.0540000, -0.0100000, "B coxa"), FindCyl(Top("femur_m"), 0.0540000, -0.0100000, "B femur"), "B: coxa / femur"
    Conc FindCyl(Top("fixe"), 0.0540000, -0.0100000, "B coxa"), FindCyl(Top("rotor_m"), 0.0540000, -0.0100000, "B rotor"), "B: coxa / rotor"
    Conc FindCyl(Top("fixe"), 0.0549878, 0.0217827, "PIN joue"), FindCyl(Top("pignon_m"), 0.0549878, 0.0217827, "PIN pignon"), "PIN: joue / pignon"
    ' glissiere V2.4b : face +n de la nervure du coulisseau (n = -2) TANGENTE au galet 623 (+n, t = -25)
    Set m = Mate2(FindPlane(Top("coulisseau_m"), 0.99452444, 0.10450423, 0.0319800, -0.0032600, -0.002, "nervure +n"), _
                  FindCyl(Top("fixe"), 0.0324007, 0.0219218, "galet +n"), 4, 0, "glissiere galets")
    asm.EditRebuild3
    asm.Extension.SaveAs3 D & "Final_leg_hexa_DROITE_meca.SLDASM", 0, 1, Nothing, Nothing, er, wr
    lg.WriteLine "SaveAs err " & er & " warn " & wr
    lg.Close
End Sub
