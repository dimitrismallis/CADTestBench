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
        # --- Parameters ---
        plate_x = 1.5
        plate_y = 1.5
        plate_h = 0.0255
    
        cut_x = 0.12
        cut_y = 0.24
    
        # --- Step 1: Base square plate (1.5 x 1.5 x 0.0255) ---
        result = cq.Workplane("XY").rect(plate_x, plate_y).extrude(plate_h)
    
        # --- Step 2: Center rectangular cutout (0.12 x 0.24) through full height ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(cut_x, cut_y)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - plate_x) < TOL, f"Overall X: expected {plate_x}, got {bb.xlen}"
        assert abs(bb.ylen - plate_y) < TOL, f"Overall Y: expected {plate_y}, got {bb.ylen}"
        assert abs(bb.zlen - plate_h) < TOL, f"Overall Z: expected {plate_h}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: plate minus rectangular through-hole
        expected_vol = (plate_x * plate_y * plate_h) - (cut_x * cut_y * plate_h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-3), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face checks: should be all planar; no cylinders
        plane_faces = result.faces("%Plane").size()
        all_faces = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
        assert plane_faces == all_faces, f"Planar faces: expected {all_faces}, got {plane_faces}"
    
        # Deterministic face count for a rectangular plate with a rectangular through-hole: 10 faces
        # (top has 2 faces, bottom has 2 faces, outer sides 4, inner cutout sides 2)
        assert all_faces == 10, f"Total faces: expected 10, got {all_faces}"
    
        # Center should be empty due to cutout
        assert not solid.isInside((0, 0, plate_h / 2), tolerance=1e-7), (
            "Center point expected to be inside the cutout (void), but isInside returned True"
        )
    
        # A point clearly inside the plate but outside the cutout should be solid
        # Choose point at x = cut_x/2 + margin, y = 0
        margin = 0.05
        test_x = (cut_x / 2) + margin
        assert solid.isInside((test_x, 0, plate_h / 2), tolerance=1e-7), (
            f"Point ({test_x},0,{plate_h/2}) expected to be inside solid, but isInside returned False"
        )
    
        # Center of mass should remain at origin due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, f"COM XY: expected (0,0), got ({com.x},{com.y})"
        assert abs(com.z - plate_h / 2) < TOL, f"COM Z: expected {plate_h/2}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00037161/gpt_generated.stl')
