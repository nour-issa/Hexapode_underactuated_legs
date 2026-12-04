Attribute VB_Name = "transp_v24"
Option Explicit
' Final_leg_hexa V2.2 : rend transparentes (60 %) les pieces qui cachent le mecanisme
Const CIBLES = "|coxa|joue|bride_servo|femur|tarse|bielle_cb_corps|"
Function BaseN(ByVal s As String) As String
    Dim i As Long
    i = InStrRev(s, "/"): If i > 0 Then s = Mid(s, i + 1)
    i = InStr(s, "^"): If i > 0 Then s = Left(s, i - 1)
    i = InStr(s, "."): If i > 0 Then s = Left(s, i - 1)
    i = InStrRev(s, "-"): If i > 0 Then If IsNumeric(Mid(s, i + 1)) Then s = Left(s, i - 1)
    i = InStrRev(s, "_"): If i > 0 Then If IsNumeric(Mid(s, i + 1)) Then s = Left(s, i - 1)
    BaseN = s
End Function
Sub Applique(ByVal c As Object, s As String)
    Dim v As Variant, ch As Variant, i As Integer, ok As Boolean, d(8) As Double
    ch = c.GetChildren
    If Not IsEmpty(ch) Then
        If UBound(ch) >= 0 Then
            For i = 0 To UBound(ch): Applique ch(i), s: Next i
            Exit Sub
        End If
    End If
    If InStr(CIBLES, "|" & BaseN(c.Name2) & "|") = 0 Then Exit Sub
    v = c.MaterialPropertyValues
    If IsEmpty(v) Then
        d(0) = 0.55: d(1) = 0.3: d(2) = 0.78: d(3) = 1: d(4) = 1: d(5) = 0.5: d(6) = 0.3
    Else
        For i = 0 To 8: d(i) = v(i): Next i
    End If
    d(7) = 0.6
    ok = c.SetMaterialPropertyValues2(d, 2, Nothing)
    If Not ok Then ok = c.SetMaterialPropertyValues2(d, 3, Array(c.ReferencedConfiguration))
    If Not ok Then c.Select4 True, Nothing, False
    s = s & BaseN(c.Name2) & ":" & ok & " "
End Sub
Sub main()
    Dim Model As Object, comps As Variant, i As Integer, s As String
    Set Model = Application.SldWorks.ActiveDoc
    Model.ClearSelection2 True
    comps = Model.GetComponents(True)
    For i = 0 To UBound(comps): Applique comps(i), s: Next i
    Model.GraphicsRedraw2
    Debug.Print s
End Sub
