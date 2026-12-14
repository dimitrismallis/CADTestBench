import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided)
        main_len = 0.636792   # along X
        main_wid = 0.56638    # along Y
    
        tab_len = 0.636792 + 0.113207 * 2  # along X
        tab_wid = 0.141509                 # along Y (thin)
    
        height = 0.099057
    
        hole_d = 0.318396
        hole_r = hole_d / 2.0
    
        # Derived expectations
        exp_x = max(main_len, tab_len)
        exp_y = main_wid + 2.0 * tab_wid
        yoff = (main_wid / 2.0) + (tab_wid / 2.0)
    
        # --------------------------
        # Step 1: Extruded main rectangle (solid)
        # --------------------------
        main_solid = cq.Workplane("XY").box(main_len, main_wid, height, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb1 = main_solid.val().BoundingBox()
        exp_vol1 = main_len * main_wid * height
        print(f"[Step 1 - Main solid] BB xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print(f"[Step 1 - Main solid] Expected xlen={main_len:.6f}, ylen={main_wid:.6f}, zlen={height:.6f}")
        print(f"[Step 1 - Main solid] Volume={main_solid.val().Volume():.9f}, expected≈{exp_vol1:.9f}")
        print(f"[Step 1 - Main solid] Faces={main_solid.faces().size()} (expected 6)")
        print(f"[Step 1 - Main solid] {'PASS' if abs(bb1.xlen-main_len)<1e-5 and abs(bb1.ylen-main_wid)<1e-5 and abs(bb1.zlen-height)<1e-5 else 'MISMATCH: main solid dims'}")
    
        # --------------------------
        # Step 2: Create two tab solids and union with main
        # Tabs are positioned to be tangent to the main rectangle (no overlap).
        # --------------------------
        tab_pos = cq.Workplane("XY").box(tab_len, tab_wid, height, centered=(True, True, False)).translate((0, +yoff, 0))
        tab_neg = cq.Workplane("XY").box(tab_len, tab_wid, height, centered=(True, True, False)).translate((0, -yoff, 0))
        combined = main_solid.union(tab_pos).union(tab_neg)
    
        # --- Debug: Step 2 ---
        bb2 = combined.val().BoundingBox()
        # Since tabs are tangent (no overlap), volume = sum
        exp_vol2 = exp_vol1 + 2.0 * (tab_len * tab_wid * height)
        print(f"[Step 2 - Union tabs] BB xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Union tabs] Expected xlen={exp_x:.6f}, ylen={exp_y:.6f}, zlen={height:.6f}")
        print(f"[Step 2 - Union tabs] Faces={combined.faces().size()} (informational; union may add faces)")
        print(f"[Step 2 - Union tabs] Volume={combined.val().Volume():.9f}, expected≈{exp_vol2:.9f}")
        print(f"[Step 2 - Union tabs] {'PASS' if abs(bb2.xlen-exp_x)<1e-5 and abs(bb2.ylen-exp_y)<1e-5 and abs(bb2.zlen-height)<1e-5 else 'MISMATCH: combined dims'}")
    
        # --------------------------
        # Step 3: Cut central through-hole
        # --------------------------
        result = combined.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        hole_vol = math.pi * (hole_r ** 2) * height
        exp_vol3 = exp_vol2 - hole_vol
        print(f"[Step 3 - Hole] BB xlen={bb3.xlen:.6f}, ylen={bb3.ylen:.6f}, zlen={bb3.zlen:.6f}")
        print(f"[Step 3 - Hole] Expected unchanged BB xlen={exp_x:.6f}, ylen={exp_y:.6f}, zlen={height:.6f}")
        print(f"[Step 3 - Hole] Cylindrical faces={cyl_faces} (expected >=1)")
        print(f"[Step 3 - Hole] Volume={result.val().Volume():.9f}, expected≈{exp_vol3:.9f}")
        print(f"[Step 3 - Hole] {'PASS' if cyl_faces>=1 else 'MISMATCH: hole not detected'}")
    
        # --------------------------
        # Final object verification (assertions)
        # --------------------------
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - exp_x) < 1e-5, f"Overall X size: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < 1e-5, f"Overall Y size: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - height) < 1e-5, f"Overall Z size: expected {height}, got {bb.zlen}"
    
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final >= 1, f"Expected >=1 cylindrical face for the hole, got {cyl_faces_final}"
    
        actual_vol = result.val().Volume()
        expected_vol = exp_vol3
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.02, f"Volume mismatch: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        # Centered hole: point at (0,0,height/2) should be void (outside the solid)
        assert not result.val().isInside((0, 0, height / 2.0), tolerance=1e-6), (
            "Hole center point expected to be outside solid (void), but isInside returned True"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00997071/gpt_generated.stl')
