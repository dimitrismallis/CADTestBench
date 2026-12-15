import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 0.47368
        W = 0.31579
        H = 0.75
    
        hole_d = 0.196206
        hole_r = hole_d / 2.0
        hole_top_below_top = 0.146132  # hole starts this far below top face
    
        slit_w = 0.007895
        slit_depth = 0.196132  # from top surface downwards
    
        TOL = 1e-5
    
        # --- Step 1: Base block ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        print(f"[Step 1 - Base block] BB (x,y,z)=({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Base block] Volume={solid1.Volume():.9f} expected={L*W*H:.9f}")
        print(f"[Step 1 - Base block] Faces={result.faces().size()} expected=6")
        ok1 = (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - H) < TOL)
        print(f"[Step 1 - Base block] {'PASS' if ok1 else 'MISMATCH: block dimensions'}")
    
        # --- Step 2: Cylindrical hole (starts 0.146132 below top, cuts down through remaining thickness) ---
        hole_cut_depth = H - hole_top_below_top  # distance from hole-top plane to bottom
    
        result = (
            result
            .faces(">Z")
            .workplane(offset=-hole_top_below_top, centerOption="CenterOfMass")
            .hole(hole_d, depth=hole_cut_depth)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_hole_vol = math.pi * (hole_r**2) * hole_cut_depth
        expected_vol2 = L * W * H - expected_hole_vol
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Hole] BB (x,y,z)=({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) expected unchanged=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 2 - Hole] Volume={vol2:.9f} expected~={expected_vol2:.9f}")
        print(f"[Step 2 - Hole] Cylindrical faces={cyl_faces2} expected>=1")
        ok2 = (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - H) < TOL and cyl_faces2 >= 1)
        print(f"[Step 2 - Hole] {'PASS' if ok2 else 'MISMATCH: bbox changed or no cylinder faces'}")
    
        # --- Step 3: Slit cut (wire-cutter style): from hole top to short edge, cut from top down to slit_depth ---
        # In XY view, slit runs along -Y from the circle edge at y=-hole_r to the block edge at y=-W/2.
        slit_len = (W / 2.0) - hole_r
        slit_center_y = - (hole_r + slit_len / 2.0)
    
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, slit_center_y)
            .rect(slit_w, slit_len)
            .cutBlind(-slit_depth)  # NEGATIVE to cut downward into the part
        )
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        vol3 = solid3.Volume()
        cyl_faces3 = result.faces("%Cylinder").size()
        plane_faces3 = result.faces("%Plane").size()
        print(f"[Step 3 - Slit] slit_len={slit_len:.6f} expected={(W/2-hole_r):.6f}, slit_center_y={slit_center_y:.6f}")
        print(f"[Step 3 - Slit] BB (x,y,z)=({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) expected unchanged=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 3 - Slit] Volume={vol3:.9f} (should be < Step2 volume {vol2:.9f})")
        print(f"[Step 3 - Slit] Cylindrical faces={cyl_faces3} (should still be >=1)")
        print(f"[Step 3 - Slit] Planar faces={plane_faces3} (sanity check; should be > 6)")
        ok3 = (abs(bb3.xlen - L) < TOL and abs(bb3.ylen - W) < TOL and abs(bb3.zlen - H) < TOL and vol3 < vol2 and cyl_faces3 >= 1)
        print(f"[Step 3 - Slit] {'PASS' if ok3 else 'MISMATCH: bbox/volume/cylinder issue'}")
    
        # --- Final object verification ---
        solidF = result.val()
        bbF = solidF.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bbF.xlen - L) < TOL, f"Overall length X: expected {L}, got {bbF.xlen}"
        assert abs(bbF.ylen - W) < TOL, f"Overall width Y: expected {W}, got {bbF.ylen}"
        assert abs(bbF.zlen - H) < TOL, f"Overall height Z: expected {H}, got {bbF.zlen}"
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Hole existence
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 1, f"Expected cylindrical face(s) for hole, got {cyl_count}"
    
        # Check hole "starts below top": point near top center should be solid, point just below hole-top should be void
        z_top = H / 2.0
        z_hole_top = z_top - hole_top_below_top
        pt_above_hole = (0.0, 0.0, z_top - 0.01)
        pt_in_hole = (0.0, 0.0, z_hole_top - 0.01)
        assert solidF.isInside(pt_above_hole, tolerance=1e-7), f"Expected {pt_above_hole} to be solid (hole starts below top), but it's void"
        assert not solidF.isInside(pt_in_hole, tolerance=1e-7), f"Expected {pt_in_hole} to be void (in hole), but it's inside solid"
    
        # Slit presence near top: point on slit centerline should be void near top
        y_slit_mid = slit_center_y
        pt_slit_top = (0.0, y_slit_mid, z_top - 0.01)
        assert not solidF.isInside(pt_slit_top, tolerance=1e-7), f"Expected {pt_slit_top} to be void (slit near top), but it's inside solid"
    
        # Slit depth: just below slit_depth from top should be solid (slit doesn't go deeper)
        pt_below_slit = (0.0, y_slit_mid, z_top - slit_depth - 0.01)
        assert solidF.isInside(pt_below_slit, tolerance=1e-7), f"Expected {pt_below_slit} to be solid (below slit depth), but it's void"
    
        # Volume sanity: final volume must be less than after hole-only
        assert solidF.Volume() < expected_vol2, f"Expected final volume < {expected_vol2}, got {solidF.Volume()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00034100/gpt_generated.stl')
