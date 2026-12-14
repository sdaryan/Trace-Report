Option Explicit
Private Const VERSION As String = "4.1"

Private Function txt(ByVal n As Long) As String
    txt = Labels.Cells(n, 1).Value2
End Function

Private Function dict() As Object
    Set dict = CreateObject("Scripting.Dictionary")
End Function

Private Function child(ByVal parent As Object, ByVal k As String) As Object
    If Not parent.Exists(k) Then parent.Add k, dict()
    Set child = parent.Item(k)
End Function

Private Sub plus(ByVal d As Object, ByVal k As String, ByVal q As Variant)
    If Not d.Exists(k) Then d.Add k, CDec(0)
    d(k) = CDec(d(k)) + q
End Sub

Private Function digits(ByVal s As String) As String
    Dim i As Long
    For i = 0 To 9
        s = Replace(Replace(s, ChrW(&H6F0 + i), CStr(i)), ChrW(&H660 + i), CStr(i))
    Next
    digits = s
End Function

Private Function qty(ByVal v As Variant, ByVal rowNum As Long) As Variant
    Dim s As String, z As String
    On Error GoTo bad
    If VarType(v) <> vbString Then
        If IsEmpty(v) Or VarType(v) = vbBoolean Then GoTo bad
        qty = CDec(v)
        Exit Function
    End If
    s = Replace(Replace(digits(Trim$(v)), ",", ""), ChrW(&H66C), "")
    s = Replace(Replace(s, "/", "."), ChrW(&H66B), ".")
    z = s
    If Left$(z, 1) = "-" Or Left$(z, 1) = "+" Then z = Mid$(z, 2)
    If z Like "*[!0-9.]*" Or z Like "*.*.*" Or Not (z Like "*#*") Then GoTo bad
    qty = CDec(Replace(s, ".", Mid$(CStr(1.5), 2, 1)))
    Exit Function
bad:
    Err.Raise 5, , "Invalid Quantity: " & rowNum
End Function

Private Function ordered(ByVal d As Object, Optional ByVal mode As Long = 0) As Variant
    Dim a As Variant, keys As Variant, i As Long, j As Long, gap As Long, k As String, s As String
    a = d.Keys: keys = d.Keys
    For i = 0 To d.Count - 1
        k = a(i)
        If mode = 1 Then
            s = digits(k)
            Do While Len(s) > 1 And Left$(s, 1) = "0"
                s = Mid$(s, 2)
            Loop
            keys(i) = Format$(Len(s), "00000") & s & ":" & k
        End If
    Next
    gap = d.Count \ 2
    Do While gap > 0
        For i = gap To d.Count - 1
            j = i: k = a(i): s = keys(i)
            Do While j >= gap
                If mode = 2 Then
                    If d(a(j - gap)) > d(k) Then Exit Do
                    If d(a(j - gap)) = d(k) And keys(j - gap) <= s Then Exit Do
                ElseIf keys(j - gap) <= s Then
                    Exit Do
                End If
                a(j) = a(j - gap): keys(j) = keys(j - gap): j = j - gap
            Loop
            a(j) = k: keys(j) = s
        Next
        gap = gap \ 2
    Loop
    ordered = a
End Function

Private Function joined(ByVal d As Object) As String
    If d.Count > 0 Then joined = Join(ordered(d), ChrW(&H60C) & " ")
End Function

Private Function referenceMap() As Object
    Dim ref As Object, w As Worksheet, r As Long, last As Long, k As String, s As String, opts As Object
    Set ref = dict(): Set w = Codes
    If w.Cells(1, 1).Value2 <> txt(12) Or w.Cells(1, 2).Value2 <> txt(10) Then Err.Raise 5, , "Check code list headers"
    last = Application.Max(w.Cells(w.Rows.Count, 1).End(xlUp).Row, w.Cells(w.Rows.Count, 2).End(xlUp).Row)
    For r = 2 To last
        k = digits(Trim$(CStr(w.Cells(r, 1).Value2))): s = Trim$(CStr(w.Cells(r, 2).Value2))
        If k <> "" Or s <> "" Then
            If k = "" Or s = "" Then Err.Raise 5, , "Incomplete code list row: " & r
            Set opts = child(ref, k): opts(s) = True
        End If
    Next
    If ref.Count = 0 Then Err.Raise 5, , "Empty code list"
    Set referenceMap = ref
End Function

Private Function station(ByVal ref As Object, ByVal pc As String, ByVal hint As String) As String
    Dim opts As Object, a As Variant
    If Not ref.Exists(digits(pc)) Then
        station = txt(13) & " (" & pc & ")"
    Else
        Set opts = ref(digits(pc))
        If opts.Count = 1 Then
            a = opts.Keys: station = a(0)
        ElseIf opts.Exists(hint) Then
            station = hint
        Else
            station = txt(14) & " (" & pc & ")"
        End If
    End If
End Function

Private Sub putText(ByVal target As Range, ByVal s As String)
    target.NumberFormat = "@"
    If Len(s) > 32766 Then Err.Raise 5, , "Text too long"
    If Len(s) > 0 Then target.Value2 = "'" & s
End Sub

Private Sub placeQty(ByVal target As Range, ByVal q As Variant)
    target.Value2 = CDbl(q)
    If q = Fix(q) Then
        target.NumberFormat = "#,##0"
    Else
        target.NumberFormat = "#,##0.0###########"
    End If
End Sub

Private Sub templateRow(ByVal w As Worksheet, ByVal r As Long, ByVal proto As Long, ByVal idx As Long)
    ' Blank format samples copied from template.xlsx, on the hidden Labels sheet.
    Dim width As Long, offsetCol As Long
    width = IIf(idx = 1, 8, 5): offsetCol = IIf(idx = 1, 3, 12)
    Labels.Cells(proto, offsetCol).Resize(1, width).Copy Destination:=w.Cells(r, 1)
    w.Rows(r).RowHeight = IIf(idx = 1, 25.05, 19.95)
End Sub

Private Sub reportFrame(ByVal w As Worksheet, ByVal idx As Long, ByVal lastRow As Long, ByVal title As String)
    Dim widths As Variant, j As Long
    If idx = 4 Then
        w.Name = txt(52)
    Else
        w.Name = txt(20 + idx)
    End If
    w.DisplayRightToLeft = True
    If idx = 1 Then
        widths = Array(23, 15, 42, 23, 24, 32, 16, 21)
    Else
        widths = Array(16, 47, 24, 19, 17, 25)
        If idx = 3 Then w.Range("A2:F" & lastRow).AutoFilter
    End If
    For j = 0 To UBound(widths)
        w.Columns(j + 1).ColumnWidth = widths(j)
    Next
    w.Cells(1, 1).Resize(1, UBound(widths) + 1).Merge
    putText w.Cells(1, 1), title
    w.Rows(1).RowHeight = IIf(idx = 1, 30, 27.6)
    w.Rows(2).RowHeight = IIf(idx = 1, 30, 21.75)
    w.Activate
    With ActiveWindow
        .DisplayGridlines = False: .SplitRow = IIf(idx = 4, 3, 2): .SplitColumn = 0: .FreezePanes = True
        If idx >= 3 Then .Zoom = 85
    End With
End Sub

Private Sub layout(ByVal w As Worksheet, ByVal idx As Long, ByVal n As Long, ByVal lastRow As Long, ByVal title As String)
    Dim body As Range, tone As Long
    tone = Choose(idx, RGB(24, 57, 91), RGB(10, 113, 109), RGB(76, 68, 139))
    w.Name = txt(20 + idx): w.DisplayRightToLeft = True: w.Tab.Color = tone
    Set body = w.Range(w.Cells(1, 1), w.Cells(lastRow, n))
    With body
        .Font.Name = "Tahoma": .Font.Size = 10: .VerticalAlignment = xlCenter: .HorizontalAlignment = xlCenter
        .RowHeight = 26: .ColumnWidth = 19: .Borders.Color = RGB(211, 223, 230)
    End With
    w.Columns(IIf(idx = 1, 3, 2)).ColumnWidth = 48
    If idx = 1 Then w.Columns(1).ColumnWidth = 27
    With body.Rows(1)
        .Merge: .Interior.Color = tone: .Font.Color = vbWhite: .Font.Bold = True: .Font.Size = 13: .RowHeight = 43: .WrapText = True
    End With
    putText w.Cells(1, 1), title
    With body.Rows(2)
        .Interior.Color = RGB(215, 235, 241): .Font.Bold = True: .RowHeight = 32: .WrapText = True
    End With
    If idx <> 1 Then w.Range(w.Cells(2, 1), w.Cells(lastRow, n)).AutoFilter
    w.Activate
    With ActiveWindow
        .DisplayGridlines = False: .SplitRow = 2: .SplitColumn = 0: .FreezePanes = True: .Zoom = 85
    End With
End Sub

Private Sub reversePanel(ByVal u As Worksheet, ByVal lastRow As Long)
    Dim v As Worksheet, j As Long, last As Long
    Labels.Range("R1:W1").Copy Destination:=u.Range("A1")
    Labels.Range("R3:W3").Copy Destination:=u.Range("A2")
    reportFrame u, 3, lastRow, txt(23)
    With u.PageSetup
        .PrintTitleRows = "$1:$2": .PrintArea = "$A$1:$F$" & lastRow
        .Zoom = False: .FitToPagesWide = 1: .FitToPagesTall = False
    End With
    Set v = u.Parent.Worksheets.Add(After:=u)
    Labels.Range("R1:W3").Copy Destination:=v.Range("A1")
    v.Range("B2:D2").Merge: v.Range("B2").NumberFormat = "@"
    reportFrame v, 4, lastRow + 1, txt(48)
    v.Rows(2).RowHeight = 30: v.Rows(3).RowHeight = 26
    v.Range("G3").Value2 = 0: last = lastRow + 1
    v.Range("F2").NumberFormat = "General"
    v.Range("F2").Formula = "=" & Replace(txt(53), "{LAST}", CStr(last))
    If last > 3 Then
        Labels.Range("R4:W4").Copy Destination:=v.Range("A4")
        v.Range("A4:H4").NumberFormat = "General"
        For j = 1 To 8
            v.Cells(4, j).Formula = "=" & Replace(Replace(Labels.Cells(4, 25 + j).Value2, "{END}", CStr(lastRow)), "{LAST}", CStr(last))
        Next
        If last > 4 Then v.Range("A4:H" & last).FillDown
        v.Rows("4:" & last).RowHeight = 22
    End If
    v.Columns("G:H").Hidden = True
    v.Calculate
End Sub

Private Sub generate(ByVal raw As Worksheet, ByVal dest As Workbook, ByVal ref As Object)
    Dim data As Variant, h As Object, i As Long, j As Long, r As Long, col(1 To 11) As Long, v(1 To 11) As String
    Dim groups As Object, units As Object, totals As Object, lots As Object, amounts As Object, semi As Object
    Dim namesByCode As Object, labs As Object, mats As Object, batches As Object, d As Object
    Dim allNames As Object, roots As Object, prod As Object, localNames As Object
    Dim p As Variant, c As Variant, b As Variant, lot As Variant, q As Variant, a As Variant, entry As Variant
    Dim sep As String, ctr As String, hint As String, rank As String, key As String, s As String, nonempty As Boolean
    Dim ws As Worksheet, t As Worksheet, u As Worksheet, top As Long, head As Long, multi As Boolean, n As Long
    Dim detailCount As Long, remaining As Long, blockSize As Long, batchRows As Object
    Dim lotNames As Object, lotRoots As Object, lotCenters As Object, lotCodes As Object
    Dim annual As Boolean, previous As String, lotTop As Long, proto As Long, subtotal As Variant, caption As String
    Dim feeds As Object, routes As Object, targets As Object, routeCount As Long, feedValues As Variant
    Set feeds = dict(): Set routes = dict()
    Set lotNames = dict(): Set lotRoots = dict(): Set lotCenters = dict(): Set lotCodes = dict()
    Set groups = dict(): Set units = dict(): Set totals = dict(): Set lots = dict(): Set amounts = dict(): Set semi = dict()
    Set namesByCode = dict(): Set labs = dict(): Set h = dict(): Set localNames = dict()
    Set allNames = dict(): Set roots = dict(): Set prod = dict(): sep = ChrW(30)
    With raw.UsedRange
        data = raw.Range(raw.Cells(1, 1), .Cells(.Rows.Count, .Columns.Count)).Value2
    End With
    If Not IsArray(data) Then Err.Raise 5, , "Empty workbook"
    For j = 1 To UBound(data, 2)
        h(Trim$(CStr(data(1, j)))) = j
    Next
    For j = 1 To 11
        If h.Exists(txt(j)) Then col(j) = h(txt(j))
        If j <= 9 And col(j) = 0 Then Err.Raise 5, , "Missing column: " & txt(j)
    Next
    For i = 2 To UBound(data, 1)
        nonempty = False
        For j = 1 To 11
            If col(j) > 0 Then
                If IsError(data(i, col(j))) Then Err.Raise 5, , "Excel error at row " & i
                v(j) = Trim$(CStr(data(i, col(j))))
                If InStr(v(j), sep) Then Err.Raise 5, , "Invalid character at row " & i
                If v(j) <> "" Then nonempty = True
            End If
        Next
        If nonempty Then
            c = v(4): b = v(6): lot = v(3): hint = v(10)
            If hint = "" Then hint = v(11)
            If c = "" Or digits(c) Like "*[!0-9]*" Then Err.Raise 5, , "Invalid material code at row " & i
            If units.Exists(c) Then
                If units(c) <> v(9) Then Err.Raise 5, , "Inconsistent unit at row " & i
            End If
            q = qty(data(i, col(8)), i): units(c) = v(9): lots(lot) = True
            ctr = station(ref, v(2), hint): rank = "4"
            For j = 1 To 3
                If ctr = txt(16 + j) Then rank = CStr(j)
            Next
            p = lot & sep & rank & sep & ctr & sep & v(1) & sep & v(2)
            prod(p) = Array(ctr, v(1), v(2), lot, rank): allNames(v(1)) = True
            Set d = child(lotNames, lot): d(v(1)) = True
            Set d = child(lotCenters, lot): d(ctr) = True
            Set d = child(lotCodes, lot): d(c) = True
            Set mats = child(groups, p): Set batches = child(mats, c): plus batches, b, q
            plus totals, c, q
            Set d = child(amounts, c): plus d, lot, q
            Set d = child(namesByCode, c): d(v(5)) = True
            key = p & sep & c: Set d = child(localNames, key): d(v(5)) = True
            Set d = child(labs, key & sep & b)
            If v(7) <> "" Then d(v(7)) = True
            If Left$(digits(c), 1) = "4" And b <> "" And b <> txt(15) And b <> "-" And b <> ChrW(&H2014) Then
                Set d = child(semi, c)
                Set targets = child(routes, c & sep & b)
                If Not targets.Exists(lot) Then detailCount = detailCount + 1
                plus targets, lot, q
                plus d, b, q
            End If
        End If
    Next
    If groups.Count = 0 Then Err.Raise 5, , "No material records"
    Set ws = dest.Worksheets(1): Set t = dest.Worksheets.Add(After:=ws): Set u = dest.Worksheets.Add(After:=t)
    annual = lots.Count > 1
    For Each p In groups.Keys
        entry = prod(p)
        If Not units.Exists(entry(2)) Then
            Set d = child(lotRoots, entry(3)): d(entry(1)) = True
            roots(entry(1)) = True
            If entry(0) = txt(17) Then
                Set mats = groups(p)
                For Each c In mats.Keys
                    If units(c) = txt(49) And station(ref, CStr(c), "") = txt(18) Then
                        Set d = child(feeds, entry(3)): Set batches = mats(c)
                        For Each b In batches.Keys
                            plus d, entry(2) & sep & c, batches(b)
                        Next
                    End If
                Next
            End If
        End If
    Next
    templateRow ws, 1, 1, 1: templateRow ws, 2, 2, 1
    For j = 1 To 8
        putText ws.Cells(2, j), txt(23 + j)
    Next
    ws.Outline.SummaryRow = xlAbove: r = 3
    For Each p In ordered(groups)
        entry = prod(p): ctr = entry(0): lot = entry(3): Set mats = groups(p)
        If annual And (lotTop = 0 Or previous <> lot) Then
            If lotTop > 0 Then ws.Rows(CStr(lotTop + 1) & ":" & CStr(r - 1)).Group
            lotTop = r: previous = lot
            templateRow ws, r, 2, 1: ws.Rows(r).RowHeight = 30
            putText ws.Cells(r, 1), IIf(lot = "", txt(15), lot): putText ws.Cells(r, 2), txt(3)
            Set d = lotNames(lot)
            If lotRoots.Exists(lot) Then Set d = lotRoots(lot)
            ws.Cells(r, 3).Resize(1, 2).Merge: putText ws.Cells(r, 3), joined(d)
            putText ws.Cells(r, 5), CStr(lotCenters(lot).Count) & " " & txt(44)
            Set d = child(feeds, lot)
            If d.Count = 1 Then
                feedValues = d.Items
                placeQty ws.Cells(r, 6), feedValues(0)
                ws.Cells(r, 6).NumberFormat = Chr(34) & txt(51) & " " & Chr(34) & Replace(ws.Cells(r, 6).NumberFormat, "#,##", "")
            Else
                putText ws.Cells(r, 6), IIf(d.Count = 0, txt(50), txt(14))
            End If
            ws.Cells(r, 7).Resize(1, 2).Merge: putText ws.Cells(r, 7), CStr(lotCodes(lot).Count) & " " & txt(45)
            r = r + 1
        End If
        top = r: blockSize = 0
        For Each c In mats.Keys
            Set batchRows = mats(c)
            blockSize = blockSize + batchRows.Count + IIf(batchRows.Count > 1, 1, 0)
        Next
        For Each c In ordered(mats, 1)
            key = p & sep & c: Set batches = mats(c): multi = batches.Count > 1: head = r
            proto = IIf(entry(4) = "1", 3, IIf(entry(4) = "2", 5, IIf(r = top, 14, 18)))
            If Not multi And r = top + blockSize - 1 And entry(4) >= "3" Then proto = 80
            templateRow ws, r, proto, 1
            putText ws.Cells(r, 2), c: putText ws.Cells(r, 3), joined(localNames(key)): putText ws.Cells(r, 7), units(c)
            subtotal = CDec(0)
            For Each b In batches.Keys
                subtotal = subtotal + batches(b)
            Next
            placeQty ws.Cells(r, 8), subtotal
            If multi Then
                putText ws.Cells(r, 4), CStr(batches.Count) & " " & txt(16)
                r = r + 1
            End If
            For Each b In ordered(batches, 2)
                If multi Then
                    proto = IIf(entry(4) = "1", 3, IIf(entry(4) = "2", 5, 15))
                    If r = top + blockSize - 1 And entry(4) >= "3" Then proto = 80
                    templateRow ws, r, proto, 1
                End If
                putText ws.Cells(r, 4), IIf(b = "", txt(15), b)
                s = joined(labs(key & sep & b))
                If s = "" Then s = ChrW(&H2014)
                putText ws.Cells(r, 5), s: placeQty ws.Cells(r, 6), batches(b): putText ws.Cells(r, 7), units(c)
                r = r + 1
            Next
            If multi Then ws.Rows(CStr(head + 1) & ":" & CStr(r - 1)).Group
        Next
        If r > top + 1 Then ws.Cells(top, 1).Resize(r - top, 1).Merge
        putText ws.Cells(top, 1), ctr
        ws.Cells(top, 1).WrapText = True
        If Left$(ctr, Len(txt(13))) = txt(13) Or Left$(ctr, Len(txt(14))) = txt(14) Then ws.Cells(top, 1).MergeArea.Interior.Color = RGB(255, 220, 156)
    Next
    If annual Then ws.Rows(CStr(lotTop + 1) & ":" & CStr(r - 1)).Group
    reportFrame ws, 1, r - 1, txt(20)
    ws.Outline.ShowLevels RowLevels:=1
    n = lots.Count + 4: a = ordered(lots)
    For j = 1 To 3
        putText t.Cells(2, j), txt(31 + j)
    Next
    For j = 0 To UBound(a)
        putText t.Cells(2, j + 4), a(j)
    Next
    putText t.Cells(2, n), txt(35): r = 3
    For Each c In ordered(totals, 1)
        putText t.Cells(r, 1), c: putText t.Cells(r, 2), joined(namesByCode(c)): putText t.Cells(r, 3), units(c)
        Set d = amounts(c)
        For j = 0 To UBound(a)
            If d.Exists(a(j)) Then
                placeQty t.Cells(r, j + 4), d(a(j))
            Else
                placeQty t.Cells(r, j + 4), 0
            End If
        Next
        placeQty t.Cells(r, n), totals(c): r = r + 1
    Next
    layout t, 2, n, r - 1, txt(22)
    u.Outline.SummaryRow = xlAbove
    r = 3
    remaining = detailCount
    If semi.Count > 0 Then
        For Each c In ordered(semi, 1)
            Set d = semi(c): routeCount = 0
            For Each b In d.Keys
                routeCount = routeCount + routes(c & sep & b).Count
            Next
            multi = annual And routeCount > 1
            If multi Then
                subtotal = CDec(0)
                For Each b In d.Keys
                    subtotal = subtotal + d(b)
                Next
                templateRow u, r, 2, 3: u.Rows(r).RowHeight = 25.05
                putText u.Cells(r, 1), c: putText u.Cells(r, 2), joined(namesByCode(c))
                putText u.Cells(r, 3), CStr(d.Count) & " " & txt(46)
                putText u.Cells(r, 4), txt(47) & " " & Replace(CStr(subtotal), Mid$(CStr(1.5), 2, 1), ".")
                u.Cells(r, 5).Copy Destination:=u.Cells(r, 6)
                putText u.Cells(r, 5), units(c): r = r + 1
            End If
            head = r
            For Each b In ordered(d)
                Set targets = routes(c & sep & b)
                For Each lot In ordered(targets)
                    remaining = remaining - 1
                    templateRow u, r, IIf(remaining = 0, 52, 3), 3
                    u.Cells(r, 5).Copy Destination:=u.Cells(r, 6)
                    putText u.Cells(r, 1), c: putText u.Cells(r, 2), joined(namesByCode(c)): putText u.Cells(r, 3), b
                    putText u.Cells(r, 6), IIf(lot = "", txt(15), lot)
                    placeQty u.Cells(r, 4), targets(lot): putText u.Cells(r, 5), units(c): r = r + 1
                Next
            Next
            If multi Then u.Rows(CStr(head) & ":" & CStr(r - 1)).Group
        Next
    End If
    reversePanel u, r - 1
    ws.Activate
End Sub

Private Function convertOne(ByVal path As String, ByVal ref As Object) As String
    Dim src As Workbook, dst As Workbook, target As String, wb As Workbook, msg As String
    On Error GoTo failed
    If LCase$(Right$(path, 5)) <> ".xlsx" Then Err.Raise 5, , "Select XLSX only"
    target = Left$(path, Len(path) - 5) & "-.xlsx"
    If Len(Dir$(target, vbNormal Or vbHidden Or vbSystem Or vbReadOnly)) > 0 Then
        convertOne = "SKIP": Exit Function
    End If
    For Each wb In Application.Workbooks
        If StrComp(wb.FullName, path, vbTextCompare) = 0 Then Err.Raise 5, , "Close the raw workbook first"
    Next
    Set src = Workbooks.Open(Filename:=path, UpdateLinks:=0, ReadOnly:=True, AddToMru:=False, IgnoreReadOnlyRecommended:=True)
    Set dst = Workbooks.Add(xlWBATWorksheet)
    generate src.Worksheets(1), dst, ref
    src.Close False: Set src = Nothing
    If Len(Dir$(target, vbNormal Or vbHidden Or vbSystem Or vbReadOnly)) > 0 Then Err.Raise 5, , "Output exists"
    dst.SaveAs Filename:=target, FileFormat:=xlOpenXMLWorkbook, AddToMru:=False
    dst.Close False: Set dst = Nothing
    convertOne = "OK": Exit Function
failed:
    msg = Err.Description
    On Error Resume Next
    If Not dst Is Nothing Then dst.Close False
    If Not src Is Nothing Then src.Close False
    convertOne = "Error: " & msg
End Function

Public Sub RunTrace()
    Dim files As Variant, f As Variant, ref As Object, result As String, msg As String, errors As String
    Dim ok As Long, skipped As Long, bad As Long, oldEvents As Boolean, oldScreen As Boolean
    oldEvents = Application.EnableEvents: oldScreen = Application.ScreenUpdating
    On Error GoTo failed
    Set ref = referenceMap()
    files = Application.GetOpenFilename("Excel (*.xlsx),*.xlsx", , "Trace Report v" & VERSION, , True)
    If Not IsArray(files) Then Exit Sub
    Application.EnableEvents = False: Application.ScreenUpdating = False
    For Each f In files
        result = convertOne(CStr(f), ref)
        Select Case result
            Case "OK": ok = ok + 1
            Case "SKIP": skipped = skipped + 1
            Case Else
                bad = bad + 1
                If Len(errors) < 700 Then errors = errors & vbCrLf & CStr(f) & vbCrLf & result
        End Select
    Next
    msg = txt(41) & ": " & ok & vbCrLf & txt(42) & ": " & skipped & vbCrLf & txt(43) & ": " & bad & errors
    GoTo finish
failed:
    msg = Err.Description
finish:
    Application.EnableEvents = oldEvents: Application.ScreenUpdating = oldScreen
    MsgBox msg, vbInformation, "Trace Report"
End Sub
