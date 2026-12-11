import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def _bb(shape):
        return shape.BoundingBox()
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        rect_w = 0.399631
        rect_h = 0.091591
        ext_len = 0.133054
    
        # Semi-hex parameters
        attach_len = rect_w * (2.0 / 3.0)
        max_width = 0.188808  # total Y width (rectangle + add-on)
        add_height = max(0.0, max_width - rect_h)
    
        x_left = -rect_w / 2.0
        x_right = x_left + attach_len
    
        y_base = rect_h / 2.0
        y_top = y_base + add_height
    
        inset = min(attach_len * 0.18, attach_len * 0.45)
    
        expected_y = max(rect_h, max_width)
    
        # Semi-hex closed loop points
        p0 = (x_left, y_base)
        p1 = (x_right, y_base)
        p2 = (x_right - inset, y_top)
        p3 = (x_left + attach_len * 0.70, y_top)
        p4 = (x_left + inset, y_top)
    
        # --- Step 1: Rectangle (inspection solid only) ---
        rect_inspect = cq.Workplane("XY").box(rect_w, rect_h, 0.0001, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        s1 = rect_inspect.val()
        bb1 = _bb(s1)
        print("[Step 1 - Rectangle (inspect solid)]")
        print(f"  BoundingBox xlen={bb1.xlen:.6f} (exp {rect_w:.6f}), ylen={bb1.ylen:.6f} (exp {rect_h:.6f}), zlen={bb1.zlen:.6f} (exp 0.000100)")
        print(f"  Volume={s1.Volume():.9f} (exp ~{rect_w*rect_h*0.0001:.9f})")
        print(f"  Faces={rect_inspect.faces().size()} (exp 6)")
        print("  " + ("PASS" if abs(bb1.xlen-rect_w) < 1e-6 and abs(bb1.ylen-rect_h) < 1e-6 else "MISMATCH: rectangle dims"))
    
        # --- Step 2: Build combined 2D sketch (rectangle + semi-hex) ---
        sk = (
            cq.Sketch()
            .rect(rect_w, rect_h)  # base rectangle
            .segment(p0, p1)       # semi-hex outline
            .segment(p1, p2)
            .segment(p2, p3)
            .segment(p3, p4)
            .segment(p4, p0)
            .assemble()
        )
    
        thin = cq.Workplane("XY").placeSketch(sk).extrude(0.0001)
    
        # --- Debug: Step 2 ---
        s2 = thin.val()
        bb2 = _bb(s2)
        print("[Step 2 - Combined profile (thin extrude)]")
        print(f"  attach_len={attach_len:.6f} (exp {(rect_w*2/3):.6f})")
        print(f"  add_height={add_height:.6f}; expected overall ylen ~ {expected_y:.6f}")
        print(f"  BoundingBox xlen={bb2.xlen:.6f} (exp ~{rect_w:.6f}), ylen={bb2.ylen:.6f} (exp ~{expected_y:.6f}), zlen={bb2.zlen:.6f} (exp 0.000100)")
        print(f"  Volume={s2.Volume():.9f}")
        print(f"  Solids={thin.solids().size()} (exp 1)")
        print("  " + ("PASS" if abs(bb2.xlen-rect_w) < 5e-4 and abs(bb2.ylen-expected_y) < 5e-4 else "MISMATCH: combined bbox"))
    
        # --- Step 3: Final extrusion ---
        result = cq.Workplane("XY").placeSketch(sk).extrude(ext_len)
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = _bb(s3)
        print("[Step 3 - Final extrude]")
        print(f"  BoundingBox xlen={bb3.xlen:.6f} (exp ~{rect_w:.6f}), ylen={bb3.ylen:.6f} (exp ~{expected_y:.6f}), zlen={bb3.zlen:.6f} (exp {ext_len:.6f})")
        print(f"  Volume={s3.Volume():.9f}")
        print(f"  Faces total={result.faces().size()}")
        print(f"  Planar faces={result.faces('%Plane').size()} (expect all planar)")
        print("  " + ("PASS" if abs(bb3.xlen-rect_w) < 5e-4 and abs(bb3.ylen-expected_y) < 5e-4 and abs(bb3.zlen-ext_len) < 5e-4 else "MISMATCH: final bbox"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        assert abs(bb.xlen - rect_w) < 5e-4, f"Overall X length: expected {rect_w}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < 5e-4, f"Overall Y width: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - ext_len) < 5e-4, f"Overall Z height: expected {ext_len}, got {bb.zlen}"
    
        # Add-on should not exceed rectangle's X span
        assert bb.xmin >= (-rect_w/2.0 - 5e-6), f"xmin expected near {-rect_w/2.0}, got {bb.xmin}"
        assert bb.xmax <= ( rect_w/2.0 + 5e-6), f"xmax expected near {rect_w/2.0}, got {bb.xmax}"
    
        # All planar faces for an extruded planar profile
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Expected all planar faces; planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # Volume sanity bounds
        rect_vol = rect_w * rect_h * ext_len
        bbox_vol = rect_w * expected_y * ext_len
        vol = solid.Volume()
        assert vol > rect_vol * 1.001, f"Volume should exceed rectangle-only ({rect_vol}); got {vol}"
        assert vol < bbox_vol * 0.999, f"Volume should be less than bounding-box prism ({bbox_vol}); got {vol}"
    
        # Center expectations: extra material is on +Y and on the left 2/3 in X
        cen = solid.Center()
        assert cen.x < 0, f"Center X should be negative (add-on on left side), got {cen.x}"
        assert cen.x > bb.xmin and cen.x < bb.xmax, f"Center X must lie within bbox [{bb.xmin}, {bb.xmax}], got {cen.x}"
        assert cen.y > 0, f"Center Y should be positive due to +Y add-on, got {cen.y}"
        assert abs(cen.z - (ext_len/2.0)) < 1e-3, f"Center Z should be near {ext_len/2.0}, got {cen.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00996368/gpt_generated.stl')
