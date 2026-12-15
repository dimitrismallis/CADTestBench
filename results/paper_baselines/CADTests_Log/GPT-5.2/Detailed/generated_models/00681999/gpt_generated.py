import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen), (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt)
        rect_w = 0.75   # along X
        rect_h = 0.5    # along Y
        cut_s  = 0.25   # square side
        depth  = 0.25   # along Z
    
        # Placement:
        # Rectangle centered at origin: top edge at +rect_h/2
        # Square top edge aligned to rectangle top edge => square center y = rect_h/2 - cut_s/2
        cut_center_x = 0.0
        cut_center_y = rect_h / 2 - cut_s / 2
    
        # --- Step 1: Create base rectangle solid (final depth) ---
        base = cq.Workplane("XY").rect(rect_w, rect_h).extrude(depth)
    
        # --- Debug: Step 1 ---
        s1 = base.val()
        bb1, (xlen1, ylen1, zlen1), ext1 = _bb_info(s1)
        expected_vol_s1 = rect_w * rect_h * depth
        print("[Step 1 - Base rectangle solid]")
        print(f"  BoundingBox (x,y,z)=({xlen1:.4f},{ylen1:.4f},{zlen1:.4f}) expected ({rect_w:.4f},{rect_h:.4f},{depth:.4f})")
        print(f"  Extents xmin/xmax/ymin/ymax/zmin/zmax = {tuple(round(v,4) for v in ext1)}")
        print(f"  Volume = {s1.Volume():.6f} expected ~{expected_vol_s1:.6f}")
        print(f"  Faces = {base.faces().size()} expected 6")
        print("  " + ("PASS" if (abs(xlen1-rect_w)<1e-6 and abs(ylen1-rect_h)<1e-6 and abs(zlen1-depth)<1e-6) else "MISMATCH: base dimensions"))
    
        # --- Step 2: Create square cutter prism positioned at top center and cut it out ---
        # Make cutter extrude longer than depth and center it on Z so it surely passes through.
        cutter = (
            cq.Workplane("XY")
            .center(cut_center_x, cut_center_y)
            .rect(cut_s, cut_s)
            .extrude(depth * 2)
            .translate((0, 0, -depth/2))  # spans z in [-depth/2, +3*depth/2] relative to base (which spans [0, depth])
        )
    
        result = base.cut(cutter)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2, (xlen2, ylen2, zlen2), ext2 = _bb_info(s2)
        expected_vol_final = (rect_w * rect_h - cut_s * cut_s) * depth
        print("[Step 2 - Square cutout applied]")
        print(f"  Cutout center (x,y)=({cut_center_x:.4f},{cut_center_y:.4f}), cut_s={cut_s:.4f}")
        print(f"  BoundingBox (x,y,z)=({xlen2:.4f},{ylen2:.4f},{zlen2:.4f}) expected ({rect_w:.4f},{rect_h:.4f},{depth:.4f})")
        print(f"  Extents xmin/xmax/ymin/ymax/zmin/zmax = {tuple(round(v,4) for v in ext2)}")
        print(f"  Volume = {s2.Volume():.6f} expected ~{expected_vol_final:.6f}")
        print(f"  Faces = {result.faces().size()} (typically 10 for a through-notch)")
        print(f"  Cylindrical faces = {result.faces('%Cylinder').size()} expected 0")
        print("  " + ("PASS" if (abs(xlen2-rect_w)<1e-6 and abs(ylen2-rect_h)<1e-6 and abs(zlen2-depth)<1e-6) else "MISMATCH: final dimensions"))
        print("  " + ("PASS" if abs(s2.Volume()-expected_vol_final)/max(expected_vol_final,1e-12) < 0.02 else "MISMATCH: final volume"))
    
        # --- Final object verification ---
        TOL = 1e-6
        VOL_REL_TOL = 0.02
    
        solid = result.val()
        bbF = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bbF.xlen - rect_w) < TOL, f"Overall X length: expected {rect_w}, got {bbF.xlen}"
        assert abs(bbF.ylen - rect_h) < TOL, f"Overall Y length: expected {rect_h}, got {bbF.ylen}"
        assert abs(bbF.zlen - depth) < TOL, f"Overall Z length: expected {depth}, got {bbF.zlen}"
    
        # Volume check (rectangle prism minus square prism)
        expected_vol = (rect_w * rect_h - cut_s * cut_s) * depth
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < VOL_REL_TOL, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # Check notch placement: point inside the cutout should be outside solid
        # (Use z midplane for robustness)
        notch_pt = (0.0, cut_center_y, depth / 2)
        assert not solid.isInside(notch_pt, tolerance=1e-9), (
            f"Notch containment: expected point {notch_pt} to be outside solid (in cutout), but it is inside"
        )
    
        # A point that should remain solid: near bottom center
        solid_pt = (0.0, -rect_h/2 + 0.05, depth / 2)
        assert solid.isInside(solid_pt, tolerance=1e-9), (
            f"Body containment: expected point {solid_pt} to be inside solid, but it is outside"
        )
    
        # No cylinders expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Face count: notched rectangular prism should be 10 planar faces
        face_count = result.faces().size()
        assert face_count == 10, f"Face count: expected 10 for notched prism, got {face_count}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00681999/gpt_generated.stl')
