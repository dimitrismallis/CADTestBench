import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 1.09115     # block length (X)
        W = 1.5         # block width  (Y)
        H = 0.361568    # block height (Z)
    
        cyl_d = 0.427203
        cyl_r = cyl_d / 2.0
        cyl_h = 0.271176
    
        TOL = 1e-4  # geometric tolerance for dims
    
        # --- Step 1: Sketch rectangle and extrude base block ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = L * W * H
        print("[Step 1 - Base block] BoundingBox "
              f"x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f} (expected {L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Base block] Volume={vol1:.9f} (expected {exp_vol1:.9f})")
        print(f"[Step 1 - Base block] Faces={result.faces().size()} (expected 6)")
        print(f"[Step 1 - Base block] Planar faces={result.faces('%Plane').size()} (expected 6)")
        ok1 = (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - H) < TOL)
        print(f"[Step 1 - Base block] {'PASS' if ok1 else 'MISMATCH: base block dimensions wrong'}")
    
        # --- Step 2: On top face, sketch circle at center and extrude cylinder up ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_r)
            .extrude(cyl_h, combine=True)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        exp_cyl_vol = math.pi * (cyl_r ** 2) * cyl_h
        exp_vol2 = exp_vol1 + exp_cyl_vol
        faces2 = result.faces().size()
        cyl_faces2 = result.faces('%Cylinder').size()
        plane_faces2 = result.faces('%Plane').size()
    
        # Note: fused cylinder replaces part of the block's top face, so face count is 8 (not 9)
        print("[Step 2 - Add cylinder] BoundingBox "
              f"x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f} (expected {L:.6f}, {W:.6f}, {(H+cyl_h):.6f})")
        print(f"[Step 2 - Add cylinder] Volume={vol2:.9f} (expected {exp_vol2:.9f})")
        print(f"[Step 2 - Add cylinder] Total faces={faces2} (expected 8 for fused boss)")
        print(f"[Step 2 - Add cylinder] Planar faces={plane_faces2} (expected 7)")
        print(f"[Step 2 - Add cylinder] Cylindrical faces={cyl_faces2} (expected 1)")
        ok2 = (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - (H + cyl_h)) < TOL)
        print(f"[Step 2 - Add cylinder] {'PASS' if ok2 else 'MISMATCH: overall dimensions wrong after cylinder'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + cyl_h)) < TOL, f"Overall Z height: expected {H + cyl_h}, got {bb.zlen}"
    
        # Placement: bottom at z=0 (since extrude goes +Z from XY)
        assert abs(bb.zmin - 0.0) < 5e-4, f"Bottom zmin: expected ~0, got {bb.zmin}"
        assert abs(bb.zmax - (H + cyl_h)) < 5e-4, f"Top zmax: expected {H + cyl_h}, got {bb.zmax}"
    
        # Face type sanity: one cylindrical lateral face for the added cylinder
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical face count: expected 1, got {cyl_faces}"
    
        # For a fused cylindrical boss on a rectangular prism:
        # planar faces = bottom(1) + 4 sides(4) + top annulus(1) + cylinder top(1) = 7
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 7, f"Planar face count: expected 7, got {plane_faces}"
    
        # Total faces should then be 7 planar + 1 cylindrical = 8
        face_count = result.faces().size()
        assert face_count == 8, f"Total face count: expected 8, got {face_count}"
    
        # Volume check (base + cylinder). Allow small tolerance due to kernel operations.
        expected_volume = (L * W * H) + (math.pi * (cyl_r ** 2) * cyl_h)
        rel_err = abs(final.Volume() - expected_volume) / expected_volume
        assert rel_err < 2e-3, f"Volume: expected {expected_volume}, got {final.Volume()} (rel err {rel_err})"
    
        # Symmetry / centering check: COM should be on X=0, Y=0 due to centering of both features
        com = cq.Shape.centerOfMass(final)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00681754/gpt_generated.stl')
