import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given in prompt; CadQuery treats them as model units, typically mm)
        L = 0.75
        W = 0.1875
        H = 0.00391
        hole_d = 0.12512
        hole_r = hole_d / 2.0
    
        TOL = 1e-4  # geometric tolerance for small dimensions
    
        # --- Step 1: Base rectangular block ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = L * W * H
        print(f"[Step 1 - Base block] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Base block] Expected dims: x={L:.6f}, y={W:.6f}, z={H:.6f}")
        print(f"[Step 1 - Base block] Volume: {vol1:.12f}, expected={expected_vol1:.12f}")
        print(f"[Step 1 - Base block] Faces: {result.faces().size()} (expected: 6)")
        dims_ok_1 = (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - H) < TOL)
        vol_ok_1 = abs(vol1 - expected_vol1) / expected_vol1 < 1e-6
        print(f"[Step 1 - Base block] {'PASS' if (dims_ok_1 and vol_ok_1 and result.faces().size()==6) else 'MISMATCH: base block incorrect'}")
    
        # --- Step 2: Center through-hole (cut) ---
        # Workplane origin is at (0,0) on top face due to centered box
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_hole_vol = math.pi * (hole_r ** 2) * H
        expected_vol2 = expected_vol1 - expected_hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Hole] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Hole] Expected dims unchanged: x={L:.6f}, y={W:.6f}, z={H:.6f}")
        print(f"[Step 2 - Hole] Volume: {vol2:.12f}, expected≈{expected_vol2:.12f}")
        print(f"[Step 2 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        dims_ok_2 = (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - H) < TOL)
        vol_ok_2 = abs(vol2 - expected_vol2) / expected_vol2 < 5e-3  # allow small kernel tolerance
        print(f"[Step 2 - Hole] {'PASS' if (dims_ok_2 and vol_ok_2 and cyl_faces==1) else 'MISMATCH: hole/cut incorrect'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall length (X): expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width (Y): expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height (Z): expected {H}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole should create exactly one cylindrical face (the wall of the through-hole)
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final == 1, f"Cylindrical faces: expected 1 (one through-hole wall), got {cyl_faces_final}"
    
        # Volume check: block minus cylinder
        actual_vol = final.Volume()
        expected_vol = expected_vol1 - (math.pi * (hole_r ** 2) * H)
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 5e-3, f"Volume: expected≈{expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Centering / symmetry check: center of bounding box should be near origin for a centered box with centered hole
        cbb = final.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL and abs(cbb.z) < TOL, (
            f"CenterOfBoundBox: expected near (0,0,0), got ({cbb.x},{cbb.y},{cbb.z})"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00000633/gpt_generated.stl')
