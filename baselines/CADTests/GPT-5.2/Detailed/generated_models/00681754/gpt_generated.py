import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        L = 1.09115      # length in X
        W = 1.5          # width in Y
        H = 0.361568     # base block height in Z
    
        cyl_d = 0.427203
        cyl_h = 0.271176
    
        # --- Step 1: Sketch rectangle on XY and extrude to form base block ---
        result = (
            cq.Workplane("XY")
            .rect(L, W)          # centered on origin
            .extrude(H)          # extrude upward (+Z) from z=0
        )
    
        # --- Step 2: On top face, sketch centered circle and extrude to form cylinder ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_d / 2.0)
            .extrude(cyl_h)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: X/Y per rectangle, Z = H + cyl_h
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + cyl_h)) < TOL, f"Overall Z height: expected {H + cyl_h}, got {bb.zlen}"
    
        # Placement: base starts at Z=0; centered in X/Y
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom Z: expected 0.0, got {bb.zmin}"
        assert abs((bb.xmin + bb.xmax) / 2.0 - 0.0) < TOL, f"X center: expected 0.0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0 - 0.0) < TOL, f"Y center: expected 0.0, got {(bb.ymin + bb.ymax)/2.0}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Faces: box (6) + cylinder adds 2 faces (top planar and cylindrical side),
        # but the box top face is replaced/merged rather than split => total 8.
        assert result.faces().size() == 8, f"Total faces: expected 8, got {result.faces().size()}"
    
        # Exactly one cylindrical face (the outer wall of the cylinder)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # Planar faces should be 7 (8 total - 1 cylindrical)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 7, f"Planar faces: expected 7, got {plane_faces}"
    
        # Volume check
        expected_vol = (L * W * H) + (math.pi * (cyl_d / 2.0) ** 2 * cyl_h)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Center of mass should lie on Z axis (x=y=0) by symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert 0.0 < com.z < (H + cyl_h), f"Center of mass Z: expected between 0 and {H + cyl_h}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00681754/gpt_generated.stl')
