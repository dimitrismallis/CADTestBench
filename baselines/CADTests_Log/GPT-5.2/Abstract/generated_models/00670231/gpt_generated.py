import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --------------------
        # Parameters (mm)
        # --------------------
        L = 80.0   # overall length in X
        W = 40.0   # overall width in Y
        T = 10.0   # thickness in Z
    
        hole_d = 12.0
        hole_r = hole_d / 2.0
    
        # Offset hole center to the left (negative X), so it is closer to left face than right face
        hole_offset_x = -10.0
        hole_offset_y = 0.0
    
        TOL = 1e-2
    
        # --------------------
        # Step 1: Rectangle extruded (base plate)
        # --------------------
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = L * W * T
        print(f"[Step 1 - Base plate] BoundingBox (x,y,z)=({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected=({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base plate] Volume={vol1:.2f} expected={expected_vol1:.2f}")
        print(f"[Step 1 - Base plate] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base plate] PASS={abs(bb1.xlen-L)<TOL and abs(bb1.ylen-W)<TOL and abs(bb1.zlen-T)<TOL and abs(vol1-expected_vol1)/expected_vol1 < 1e-6}")
    
        # --------------------
        # Step 2: Add circular through-hole (slightly left of center)
        # --------------------
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(hole_offset_x, hole_offset_y)
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_hole_vol = math.pi * (hole_r ** 2) * T
        expected_vol2 = expected_vol1 - expected_hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Hole] BoundingBox (x,y,z)=({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected unchanged=({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Hole] Volume={vol2:.2f} expected~={expected_vol2:.2f} (base - cyl)")
        print(f"[Step 2 - Hole] Cylindrical faces={cyl_faces} expected>=1")
        print(f"[Step 2 - Hole] PASS={abs(bb2.xlen-L)<TOL and abs(bb2.ylen-W)<TOL and abs(bb2.zlen-T)<TOL and cyl_faces>=1}")
    
        # --------------------
        # Final object verification
        # --------------------
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Debug for point containment checks (soft checks)
        # Point expected to be in the hole void (mid-thickness)
        p_hole_mid = (hole_offset_x, hole_offset_y, T / 2.0)
        # Point expected to be in material (near center but shifted away from hole)
        p_solid_mid = (0.0, W * 0.45, T / 2.0)
        inside_hole_point = solid.isInside(p_hole_mid, tolerance=1e-6)
        inside_solid_point = solid.isInside(p_solid_mid, tolerance=1e-6)
        print(f"[Final Debug - isInside] isInside(hole_center_mid={p_hole_mid})={inside_hole_point} expected=False")
        print(f"[Final Debug - isInside] isInside(solid_mid={p_solid_mid})={inside_solid_point} expected=True")
        print(f"[Final Debug - isInside] PASS={(inside_hole_point is False) and (inside_solid_point is True)}")
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Hole existence (at least one cylindrical face)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Expected cylindrical face(s) for hole, got {cyl_faces}"
    
        # Volume check (allow small tolerance due to kernel/boolean details)
        expected_total_vol = expected_vol1 - (math.pi * (hole_r ** 2) * T)
        rel_err = abs(solid.Volume() - expected_total_vol) / expected_total_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_total_vol:.3f}, got {solid.Volume():.3f} (rel err {rel_err:.3%})"
    
        # Off-center requirement: hole center is closer to left face than right face.
        dist_left = (hole_offset_x - (-L / 2.0))
        dist_right = ((L / 2.0) - hole_offset_x)
        assert dist_left < dist_right, f"Hole not closer to left: dist_left={dist_left}, dist_right={dist_right}"
    
        # Sanity: hole should still be fully inside the plate in X direction
        assert hole_offset_x - hole_r > -L/2.0, f"Hole would break out left side: (x-r)={hole_offset_x-hole_r}, left={-L/2.0}"
        assert hole_offset_x + hole_r < L/2.0, f"Hole would break out right side: (x+r)={hole_offset_x+hole_r}, right={L/2.0}"
    
        # Robust void/material checks using isInside:
        assert solid.isInside(p_hole_mid, tolerance=1e-6) is False, (
            f"Hole void check failed: point {p_hole_mid} should be outside solid (in hole), got isInside=True"
        )
        assert solid.isInside(p_solid_mid, tolerance=1e-6) is True, (
            f"Material check failed: point {p_solid_mid} should be inside solid, got isInside=False"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670231/gpt_generated.stl')
