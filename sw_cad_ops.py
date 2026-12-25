import pythoncom
import win32com.client


def _prop_or_call(obj, attr_name):
    val = getattr(obj, attr_name)
    return val() if callable(val) else val


class SolidWorksCadOps:
    def __init__(self):
        pythoncom.CoInitialize()
        self.swApp = win32com.client.GetActiveObject("SldWorks.Application")
        self._empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
        self._last_sketch_name = None

    def _model(self):
        doc = self.swApp.ActiveDoc
        if not doc:
            raise RuntimeError("افتح Part جديد في SolidWorks أولاً.")
        doc_type = _prop_or_call(doc, "GetType")
        if doc_type != 1:
            raise RuntimeError("المستند النشط ليس Part.")
        return doc

    def _select_front_plane(self, doc):
        for name in ("Front Plane", "Front", "المستوى الأمامي"):
            try:
                if doc.Extension.SelectByID2(name, "PLANE", 0.0, 0.0, 0.0, False, 0, self._empty_callout, 0):
                    return True
            except Exception:
                pass

        feat = doc.FirstFeature()
        while feat is not None:
            ftype = _prop_or_call(feat, "GetTypeName2")
            if ftype == "RefPlane":
                fname = str(_prop_or_call(feat, "Name"))
                if any(k in fname.lower() for k in ("front", "أمام")):
                    if feat.Select2(False, 0):
                        return True
            feat = feat.GetNextFeature()

        raise RuntimeError("تعذر تحديد Front Plane.")

    def start_front_sketch(self):
        doc = self._model()
        doc.ClearSelection2(True)
        self._select_front_plane(doc)
        doc.SketchManager.InsertSketch(True)
        return doc

    def _get_last_sketch_name(self, doc):
        feat = doc.FirstFeature()
        last_sketch = None
        while feat is not None:
            ftype = _prop_or_call(feat, "GetTypeName2")
            if ftype == "ProfileFeature":
                last_sketch = str(_prop_or_call(feat, "Name"))
            feat = feat.GetNextFeature()
        return last_sketch

    def _select_last_sketch(self, doc):
        name = self._last_sketch_name or self._get_last_sketch_name(doc)
        if not name:
            raise RuntimeError("لا يوجد Sketch للعمل عليه.")
        doc.ClearSelection2(True)
        try:
            if doc.Extension.SelectByID2(name, "SKETCH", 0.0, 0.0, 0.0, False, 0, self._empty_callout, 0):
                return
        except Exception:
            pass

        feat = doc.FirstFeature()
        while feat is not None:
            ftype = _prop_or_call(feat, "GetTypeName2")
            fname = str(_prop_or_call(feat, "Name"))
            if ftype == "ProfileFeature" and fname == name:
                if feat.Select2(False, 0):
                    return
            feat = feat.GetNextFeature()
        raise RuntimeError(f"تعذر تحديد {name}.")

    def draw_rectangle(self, x1: float, y1: float, x2: float, y2: float):
        doc = self.start_front_sketch()
        seg = doc.SketchManager.CreateCornerRectangle(x1, y1, 0.0, x2, y2, 0.0)
        if not seg:
            raise RuntimeError("فشل رسم المستطيل.")
        doc.SketchManager.InsertSketch(True)
        self._last_sketch_name = self._get_last_sketch_name(doc)
        doc.ViewZoomtofit2()

    def draw_circle(self, cx: float, cy: float, radius: float):
        doc = self.start_front_sketch()
        seg = doc.SketchManager.CreateCircleByRadius(cx, cy, 0.0, radius)
        if not seg:
            raise RuntimeError("فشل رسم الدائرة.")
        doc.SketchManager.InsertSketch(True)
        self._last_sketch_name = self._get_last_sketch_name(doc)
        doc.ViewZoomtofit2()

    def extrude_last_sketch(self, depth_m: float = 0.02):
        doc = self._model()
        self._select_last_sketch(doc)
        feat = doc.FeatureManager.FeatureExtrusion2(
            True, False, False, 0, 0, depth_m, 0.0,
            False, False, False, False, 0.0, 0.0,
            False, False, False, False, True, True, True, 0, 0, False
        )
        doc.ClearSelection2(True)
        if not feat:
            raise RuntimeError("فشل Extrude (تأكد أن Sketch مغلق).")
        doc.ViewZoomtofit2()
        return feat

    def cut_last_sketch(self, depth_m: float = 0.015):
        doc = self._model()
        self._select_last_sketch(doc)
        feat = doc.FeatureManager.FeatureCut3(
            True, False, False, 0, 0, depth_m, 0.0,
            False, False, False, False, 0.0, 0.0,
            False, False, False, False, False, False, False,
            False, False, False, 0, 0, False, False
        )
        doc.ClearSelection2(True)
        if not feat:
            raise RuntimeError("فشل Cut.")
        doc.ViewZoomtofit2()
        return feat
