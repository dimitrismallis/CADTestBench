import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        L = 60.0          # length in X
        W = 40.0          # width in Y
        T = 6.0           # thickness in Z
        hole_d = 12.0     # through-hole diameter
    
        TOL = 1e-2
    
        # --- Step 1: Create rectangular plate (as a box) ---
        # Centered at origin: x in [-L/2, L/2], y in [-W/2, W/2], z in [-T/2, T/2]
        result = cq.Workplane("XY").box(L, W, T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print("[Step 1 - Base plate] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected ({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base plate] Volume: {s1.Volume():.2f} expected {L*W*T:.2f}")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} expected 6")
        ok_step1 = (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - T) < TOL)
        print(f"[Step 1 - Base plate] {'PASS' if ok_step1 else 'MISMATCH: dimensions not as expected'}")
    
        # --- Step 2: Cut circular hole through the middle ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = L * W * T - (math.pi * (hole_d / 2) ** 2 * T)
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 2 - Through hole] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected unchanged ({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Through hole] Volume: {s2.Volume():.2f} expected {expected_vol2:.2f}")
        print(f"[Step 2 - Through hole] Cylindrical faces: {cyl_faces} expected 1 (single through-hole wall)")
        ok_step2 = (
            abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - T) < TOL
            and cyl_faces >= 1
        )
        print(f"[Step 2 - Through hole] {'PASS' if ok_step2 else 'MISMATCH: hole/dimensions check failed'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Must still be centered on origin (given centered box + centered hole)
        c = final.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, f"Center: expected ~ (0,0,0), got ({c.x},{c.y},{c.z})"
    
        # Hole existence: cylindrical face count should be 1 for a simple through-hole in a plate
        cyl = result.faces("%Cylinder").size()
        assert cyl == 1, f"Cylindrical faces: expected 1 (one hole wall), got {cyl}"
    
        # Volume check (within ~1% to allow kernel tolerance differences)
        expected_vol = L * W * T - (math.pi * (hole_d / 2) ** 2 * T)
        actual_vol = final.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}, rel_err={rel_err:.4f}"
    
        # Sanity: should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00000633/gpt_generated.stl')
