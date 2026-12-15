import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Parameters ---
        height_y = 0.26068
        outer_d = 1.5
        outer_r = outer_d / 2.0
    
        # "diameter reduced by 0.013033 units from both sides"
        side_reduction = 0.013033
        inner_d = outer_d - 2.0 * side_reduction
        inner_r = inner_d / 2.0
    
        print("[Step 1 - Params] height_y =", height_y)
        print("[Step 1 - Params] outer_d =", outer_d, "outer_r =", outer_r)
        print("[Step 1 - Params] side_reduction =", side_reduction)
        print("[Step 1 - Params] inner_d =", inner_d, "inner_r =", inner_r)
        print("[Step 1 - Params] PASS" if (0 < inner_d < outer_d) else "[Step 1 - Params] MISMATCH: inner_d invalid")
    
        # --- Step 2: 2D annulus profile on XZ plane (extrusion normal is along Y) ---
        ring_profile = cq.Workplane("XZ").circle(outer_r).circle(inner_r)
    
        # --- Debug: Step 2 ---
        print(f"[Step 2 - Profile] Stack size: {ring_profile.size()} (pending wires/profile)")
        print(f"[Step 2 - Profile] Intended OD: {outer_d}, ID: {inner_d}")
    
        # --- Step 3: Extrude along Y to create the ring solid ---
        # CadQuery can sometimes center extrusion about the sketch plane depending on context/version.
        # We'll extrude, then translate so the final solid spans y=[0, height_y].
        result = ring_profile.extrude(height_y)
    
        # --- Debug: Step 3 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = math.pi * height_y * (outer_r**2 - inner_r**2)
    
        print(f"[Step 3 - Extrude] BoundingBox (x,y,z)=({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})")
        print(f"[Step 3 - Extrude] Y-range: ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f} (target 0..{height_y})")
        print(f"[Step 3 - Extrude] Volume={vol:.9f}, expected={expected_vol:.9f}")
        print(f"[Step 3 - Extrude] Faces total={result.faces().size()}, planar={result.faces('%Plane').size()}, cylindrical={result.faces('%Cylinder').size()}")
        print("[Step 3 - Extrude] PASS" if abs(bb.ylen - height_y) < 1e-6 else "[Step 3 - Extrude] MISMATCH: extrude height wrong")
    
        # --- Step 4: Translate so extrusion is from y=0 to y=height_y ---
        # Shift by -ymin, making ymin=0.
        shift_y = -bb.ymin
        result = result.translate((0, shift_y, 0))
    
        # --- Debug: Step 4 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 4 - Translate] Applied shift_y={shift_y:.6f}")
        print(f"[Step 4 - Translate] Y-range: ymin={bb2.ymin:.6f}, ymax={bb2.ymax:.6f} (target 0..{height_y})")
        print(
            "[Step 4 - Translate] " +
            ("PASS" if (abs(bb2.ymin - 0.0) < 1e-6 and abs(bb2.ymax - height_y) < 1e-6) else
             "MISMATCH: Y-range not aligned to 0..height")
        )
    
        # --- Final object verification ---
        TOL = 1e-4
    
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - outer_d) < 1e-3, f"Overall X size: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.zlen - outer_d) < 1e-3, f"Overall Z size: expected {outer_d}, got {bb.zlen}"
        assert abs(bb.ylen - height_y) < 1e-6, f"Overall Y size: expected {height_y}, got {bb.ylen}"
    
        # Enforce one-sided placement along Y after translation
        assert abs(bb.ymin - 0.0) < 1e-6, f"Y min: expected 0.0, got {bb.ymin}"
        assert abs(bb.ymax - height_y) < 1e-6, f"Y max: expected {height_y}, got {bb.ymax}"
    
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical face count: expected 2 (inner+outer), got {result.faces('%Cylinder').size()}"
        )
        assert result.faces("%Plane").size() == 2, (
            f"Planar face count: expected 2 (ends), got {result.faces('%Plane').size()}"
        )
    
        actual_vol = result.val().Volume()
        expected_vol = math.pi * height_y * (outer_r**2 - inner_r**2)
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol else 0.0
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.6f})"
    
        cbb = result.val().CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"CenterOfBoundBox X: expected 0, got {cbb.x}"
        assert abs(cbb.z) < TOL, f"CenterOfBoundBox Z: expected 0, got {cbb.z}"
        assert abs(cbb.y - height_y / 2.0) < 1e-6, f"CenterOfBoundBox Y: expected {height_y/2.0}, got {cbb.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670279/gpt_generated.stl')
