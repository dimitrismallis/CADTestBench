import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_str(bb):
        return (
            f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} | "
            f"x=[{bb.xmin:.6f},{bb.xmax:.6f}] y=[{bb.ymin:.6f},{bb.ymax:.6f}] z=[{bb.zmin:.6f},{bb.zmax:.6f}]"
        )
    
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        width = 0.75
        diameter = 0.249945
        radius = diameter / 2.0
        z_offset = 0.125404
    
        # --- Step 1: Base cylinder (height=width, diameter as given) ---
        cyl1 = cq.Workplane("XY").cylinder(width, radius)
    
        # --- Debug: Step 1 ---
        s1 = cyl1.val()
        bb1 = s1.BoundingBox()
        expected_vol_cyl = math.pi * radius * radius * width
        print("[Step 1 - Cylinder 1] BoundingBox:", _bb_str(bb1))
        print(f"[Step 1 - Cylinder 1] Expected bbox ~ xlen=ylen={diameter:.6f}, zlen={width:.6f}")
        print(f"[Step 1 - Cylinder 1] Volume={s1.Volume():.9f}, expected={expected_vol_cyl:.9f}")
        print(f"[Step 1 - Cylinder 1] Faces={cyl1.faces().size()} (expected typically 3: top/bottom/cyl)")
        print(
            "[Step 1 - Cylinder 1]",
            "PASS"
            if (
                abs(bb1.xlen - diameter) < 1e-5
                and abs(bb1.ylen - diameter) < 1e-5
                and abs(bb1.zlen - width) < 1e-5
            )
            else "MISMATCH: dimensions not as expected",
        )
    
        # --- Step 2: Second cylinder translated along +Z by z_offset ---
        cyl2 = cq.Workplane("XY").cylinder(width, radius).translate((0, 0, z_offset))
    
        # --- Debug: Step 2 ---
        s2 = cyl2.val()
        bb2 = s2.BoundingBox()
        print("[Step 2 - Cylinder 2 translated] BoundingBox:", _bb_str(bb2))
        print(f"[Step 2 - Cylinder 2 translated] Expected z range shift by +{z_offset:.6f}")
        print(f"[Step 2 - Cylinder 2 translated] Volume={s2.Volume():.9f}, expected={expected_vol_cyl:.9f}")
        print(f"[Step 2 - Cylinder 2 translated] Faces={cyl2.faces().size()} (expected typically 3)")
        print(
            "[Step 2 - Cylinder 2 translated]",
            "PASS"
            if (abs(bb2.zmin - (bb1.zmin + z_offset)) < 1e-6 and abs(bb2.zmax - (bb1.zmax + z_offset)) < 1e-6)
            else "MISMATCH: Z translation not as expected",
        )
    
        # --- Step 3: Subtract cylinder 2 from cylinder 1 ---
        # This leaves ONLY the non-overlapped segment of cyl1.
        crescent = cyl1.cut(cyl2)
    
        # --- Debug: Step 3 ---
        s3 = crescent.val()
        bb3 = s3.BoundingBox()
        vol3 = s3.Volume()
    
        # Overlap along Z is (width - z_offset). Remaining height = z_offset (since z_offset < width).
        remaining_h = max(0.0, min(width, z_offset))
        expected_vol_crescent = math.pi * radius * radius * remaining_h
    
        print("[Step 3 - Cut (crescent)] BoundingBox:", _bb_str(bb3))
        print(f"[Step 3 - Cut (crescent)] Expected remaining Z height ~ {remaining_h:.6f}")
        print(f"[Step 3 - Cut (crescent)] Volume={vol3:.9f}, expected~={expected_vol_crescent:.9f}")
        print(
            f"[Step 3 - Cut (crescent)] Faces={crescent.faces().size()}, "
            f"CylFaces={crescent.faces('%Cylinder').size()}, PlaneFaces={crescent.faces('%Plane').size()}"
        )
        print(
            "[Step 3 - Cut (crescent)]",
            "PASS"
            if (vol3 > 0 and abs(bb3.zlen - remaining_h) < 1e-6)
            else "MISMATCH: cut result unexpected (volume or remaining height)",
        )
    
        # --- Step 4: Translate by half the width in -Y direction to center it (per request) ---
        result = crescent.translate((0, -width / 2.0, 0))
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4 = s4.BoundingBox()
        print("[Step 4 - Final translate -Y(width/2)] BoundingBox:", _bb_str(bb4))
        print(f"[Step 4 - Final translate -Y(width/2)] Requested Y shift = {-width/2.0:.6f}")
        print(f"[Step 4 - Final translate -Y(width/2)] Volume={s4.Volume():.9f} (should match Step 3)")
        print(
            "[Step 4 - Final translate -Y(width/2)]",
            "PASS" if abs((bb4.ymin + bb4.ymax) / 2.0 + width / 2.0) < 1e-6 else "MISMATCH: Y translation incorrect",
        )
    
        # --- Final object verification ---
        TOL_DIM = 1e-6
        TOL_VOL_REL = 1e-3  # boolean ops can introduce minor numeric differences
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall X/Y should remain cylinder diameter
        assert abs(bb.xlen - diameter) < 1e-5, f"X length: expected {diameter}, got {bb.xlen}"
        assert abs(bb.ylen - diameter) < 1e-5, f"Y length: expected {diameter}, got {bb.ylen}"
    
        # Remaining Z height should be z_offset (since z_offset < width in this problem)
        expected_zlen = remaining_h
        assert abs(bb.zlen - expected_zlen) < TOL_DIM, f"Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Z extents: should keep cyl1's bottom, and top should be bottom + remaining_h
        assert abs(bb.zmin - bb1.zmin) < TOL_DIM, f"Zmin: expected {bb1.zmin}, got {bb.zmin}"
        assert abs(bb.zmax - (bb1.zmin + expected_zlen)) < TOL_DIM, f"Zmax: expected {bb1.zmin + expected_zlen}, got {bb.zmax}"
    
        # Requested Y translation: bounding box center in Y should be at -width/2
        y_center = (bb.ymin + bb.ymax) / 2.0
        assert abs(y_center - (-width / 2.0)) < TOL_DIM, f"Y center: expected {-width/2.0}, got {y_center}"
    
        # Volume should be cylinder cross-section area * remaining height
        expected_vol = expected_vol_crescent
        vol = solid.Volume()
        rel_err = abs(vol - expected_vol) / expected_vol if expected_vol != 0 else abs(vol - expected_vol)
        assert rel_err < TOL_VOL_REL, f"Volume: expected ~{expected_vol}, got {vol}, rel_err={rel_err}"
    
        # Feature sanity
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() >= 1, f"Cylindrical faces: expected >=1, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() >= 2, f"Planar faces: expected >=2, got {result.faces('%Plane').size()}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00673733/gpt_generated.stl')
