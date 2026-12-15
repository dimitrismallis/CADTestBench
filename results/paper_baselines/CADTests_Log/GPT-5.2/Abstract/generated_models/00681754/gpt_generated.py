import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        L = 80.0          # rectangle length (X)
        W = 40.0          # rectangle width (Y)
        H_block = 20.0    # block height (Z)
        D_cyl = L / 4.0   # cylinder diameter requirement
        R_cyl = D_cyl / 2.0
        H_cyl = 25.0      # cylinder height above the block
    
        TOL = 1e-2
    
        # --- Step 1: Sketch rectangle and extrude to create rectangular block ---
        result = cq.Workplane("XY").rect(L, W).extrude(H_block)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = L * W * H_block
        print("[Step 1 - Rectangular block]")
        print(f"  BoundingBox (x,y,z) = ({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) mm; expected=({L:.2f}, {W:.2f}, {H_block:.2f})")
        print(f"  Volume = {vol1:.2f} mm^3; expected={expected_vol1:.2f} mm^3")
        print(f"  Faces total = {result.faces().size()} (expected: 6 for a box)")
        print(f"  Planar faces = {result.faces('%Plane').size()} (expected: 6)")
        print(
            "  PASS"
            if (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - H_block) < TOL
                and abs(vol1 - expected_vol1) / expected_vol1 < 1e-6)
            else "  MISMATCH: block dimensions/volume not as expected"
        )
    
        # --- Step 2: Sketch centered circle on top face and extrude up to create cylinder ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(R_cyl)
            .extrude(H_cyl)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_vol2 = expected_vol1 + math.pi * (R_cyl ** 2) * H_cyl
        print("[Step 2 - Cylinder on top]")
        print(f"  Cylinder diameter set to D_cyl = {D_cyl:.2f} mm (expected: L/4 = {L/4.0:.2f} mm)")
        print(f"  BoundingBox (x,y,z) = ({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) mm; expected z={H_block + H_cyl:.2f}")
        print(f"  Volume = {vol2:.2f} mm^3; expected≈{expected_vol2:.2f} mm^3 (block + cylinder)")
        print(f"  Faces total = {result.faces().size()} (should be > 6 after adding cylinder)")
        print(f"  Cylindrical faces = {result.faces('%Cylinder').size()} (expected: 1 for the cylinder side face)")
        print(
            "  PASS"
            if (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - (H_block + H_cyl)) < TOL
                and result.faces('%Cylinder').size() >= 1)
            else "  MISMATCH: overall dimensions or missing cylindrical face(s)"
        )
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: cylinder should not change X/Y extents because it is centered and smaller than block
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H_block + H_cyl)) < TOL, f"Overall Z height: expected {H_block + H_cyl}, got {bb.zlen}"
    
        # Feature existence checks
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected at least 1 (cylinder side), got {cyl_faces}"
    
        # Top face should be planar (top of cylinder)
        top_faces = result.faces(">Z").size()
        assert top_faces == 1, f"Top faces at max Z: expected 1 (cylinder top), got {top_faces}"
        assert result.faces(">Z").faces("%Plane").size() == 1, "Top face: expected planar circular face"
    
        # Volume check (allow small kernel tolerance)
        expected_total_vol = expected_vol1 + math.pi * (R_cyl ** 2) * H_cyl
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 0.01, f"Volume: expected≈{expected_total_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.4f})"
    
        # Cylinder centered on block: center of mass should lie on X=0,Y=0 by symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected 0 by symmetry, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected 0 by symmetry, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00681754/gpt_generated.stl')
