import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        cyl_h = 0.468766
        cyl_d = 1.31858
        cyl_r = cyl_d / 2.0
    
        box_l = 1.5
        box_w = 0.1875
        box_h = 0.075
    
        TOL = 1e-6
    
        # --- Step 1: Base cylinder (centered at origin) ---
        cyl = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Debug: Step 1 ---
        cyl_s = cyl.val()
        bb = cyl_s.BoundingBox()
        expected_vol_cyl = math.pi * cyl_r**2 * cyl_h
        print("[Step 1 - Cylinder] BoundingBox:",
              f"x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}",
              f"(expected x=y≈{cyl_d:.6f}, z≈{cyl_h:.6f})")
        print(f"[Step 1 - Cylinder] Volume: {cyl_s.Volume():.9f} (expected {expected_vol_cyl:.9f})")
        print(f"[Step 1 - Cylinder] Faces: {cyl.faces().size()} (expected 3: top, bottom, side)")
        print("[Step 1 - Cylinder] PASS"
              if (abs(bb.xlen - cyl_d) < 1e-4 and abs(bb.ylen - cyl_d) < 1e-4 and abs(bb.zlen - cyl_h) < 1e-4)
              else "[Step 1 - Cylinder] MISMATCH: dimensions not as expected")
    
        # --- Step 2: Rectangular prism positioned on top of cylinder ---
        z_shift = (cyl_h / 2.0) + (box_h / 2.0)
        box = cq.Workplane("XY").box(box_l, box_w, box_h).translate((0, 0, z_shift))
    
        # --- Debug: Step 2 ---
        box_s = box.val()
        bb2 = box_s.BoundingBox()
        expected_vol_box = box_l * box_w * box_h
        print("[Step 2 - Box] z_shift used:", f"{z_shift:.6f} (expected {(cyl_h/2 + box_h/2):.6f})")
        print("[Step 2 - Box] BoundingBox:",
              f"x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}",
              f"(expected x={box_l:.6f}, y={box_w:.6f}, z={box_h:.6f})")
        print(f"[Step 2 - Box] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f} (expected zmin≈{cyl_h/2:.6f})")
        print(f"[Step 2 - Box] Volume: {box_s.Volume():.9f} (expected {expected_vol_box:.9f})")
        print(f"[Step 2 - Box] Faces: {box.faces().size()} (expected 6 for a box)")
        print("[Step 2 - Box] PASS"
              if (abs(bb2.xlen - box_l) < 1e-4 and abs(bb2.ylen - box_w) < 1e-4 and abs(bb2.zlen - box_h) < 1e-4
                  and abs(bb2.zmin - (cyl_h/2.0)) < 1e-4)
              else "[Step 2 - Box] MISMATCH: placement/dimensions not as expected")
    
        # --- Step 3: Union (final model) ---
        result = cyl.union(box)
    
        # --- Debug: Step 3 ---
        res_s = result.val()
        bb3 = res_s.BoundingBox()
        expected_x = max(cyl_d, box_l)
        expected_y = max(cyl_d, box_w)
        expected_z = cyl_h + box_h
        expected_vol_total = expected_vol_cyl + expected_vol_box  # should touch at interface, no overlap volume
        print("[Step 3 - Union] BoundingBox:",
              f"x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}",
              f"(expected x≈{expected_x:.6f}, y≈{expected_y:.6f}, z≈{expected_z:.6f})")
        print(f"[Step 3 - Union] zmin={bb3.zmin:.6f}, zmax={bb3.zmax:.6f} (expected zmin≈{-cyl_h/2:.6f}, zmax≈{(cyl_h/2+box_h):.6f})")
        print(f"[Step 3 - Union] Volume: {res_s.Volume():.9f} (expected {expected_vol_total:.9f})")
        print(f"[Step 3 - Union] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 3 - Union] Faces: {result.faces().size()} (informational; depends on merge)")
        print("[Step 3 - Union] PASS"
              if (abs(bb3.xlen - expected_x) < 1e-4 and abs(bb3.ylen - expected_y) < 1e-4 and abs(bb3.zlen - expected_z) < 1e-4
                  and result.solids().size() == 1)
              else "[Step 3 - Union] MISMATCH: overall dims/solid count not as expected")
    
        # --- Final object verification ---
        final_s = result.val()
        bb = final_s.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - expected_x) < 1e-4, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < 1e-4, f"Overall Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < 1e-4, f"Overall Z length: expected {expected_z}, got {bb.zlen}"
    
        # Placement: bottom at -cyl_h/2, top at cyl_h/2 + box_h
        assert abs(bb.zmin - (-cyl_h / 2.0)) < 1e-4, f"zmin: expected {-cyl_h/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - (cyl_h / 2.0 + box_h)) < 1e-4, f"zmax: expected {cyl_h/2.0 + box_h}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volume check (should be additive; interface contact has zero volume)
        actual_vol = final_s.Volume()
        assert abs(actual_vol - expected_vol_total) / expected_vol_total < 1e-6, (
            f"Volume: expected {expected_vol_total}, got {actual_vol}"
        )
    
        # Sanity: cylinder should contribute a cylindrical face in final (side wall)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Expected at least 1 cylindrical face from cylinder side wall, got {cyl_faces}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00019015/gpt_generated.stl')
