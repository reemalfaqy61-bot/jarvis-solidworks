import pythoncom
import win32com.client

pythoncom.CoInitialize()
sw = win32com.client.GetActiveObject("SldWorks.Application")
doc = sw.ActiveDoc
print("ActiveDoc:", doc)
if doc:
    doc_type = doc.GetType() if callable(getattr(doc, "GetType", None)) else doc.GetType
    print("Type:", doc_type)

    empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
    selected = False
    for name in ("Front Plane", "Front", "المستوى الأمامي"):
        try:
            ok = doc.Extension.SelectByID2(name, "PLANE", 0.0, 0.0, 0.0, False, 0, empty_callout, 0)
            print("Select", name, "->", ok)
            if ok:
                selected = True
                break
        except Exception as e:
            print("Select err", name, "->", e)

    if not selected:
        # بديل: تحديد أول مستوى متاح من شجرة المعالم
        feat = doc.FirstFeature()
        while feat is not None:
            ftype = feat.GetTypeName2
            ftype = ftype() if callable(ftype) else ftype
            if ftype == "RefPlane":
                fname = feat.Name() if callable(feat.Name) else feat.Name
                print("Trying RefPlane:", fname)
                ok = feat.Select2(False, 0)
                print("Select2 ->", ok)
                if ok:
                    selected = True
                    break
            feat = feat.GetNextFeature()

    doc.SketchManager.InsertSketch(True)
    seg = doc.SketchManager.CreateCornerRectangle(-0.025, -0.025, 0.0, 0.025, 0.025, 0.0)
    print("Rect seg:", seg)
    doc.SketchManager.InsertSketch(True)
    doc.ViewZoomtofit2()
