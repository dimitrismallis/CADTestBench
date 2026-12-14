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
        # --- Parameters (units as given by prompt) ---
        cyl_d = 0.02262
        cyl_r = cyl_d / 2.0
        cyl_h = 0.75
    
        hole_d = 0.015476
        hole_r = hole_d / 2.0
    
        # Provided placements (interpreted as radial edge offsets from OD to hole tangent)
        off_top = 0.004167
        off_bot_outer = 0.123228
        off_bot_inner = 0.06399
    
        def hole_center_radius(edge_offset: float) -> float:
            return cyl_r - edge_offset - hole_r
    
        r_top = hole_center_radius(off_top)
        r_bot_outer = hole_center_radius(off_bot_outer)
        r_bot_inner = hole_center_radius(off_bot_inner)
    
        # --- Step 1: Base cylinder along +Z ---
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_r, centered=(True, True, False))
    
        # --- Step 2: Top hole (near top face), through all ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(r_top, 0.0)])
            .hole(hole_d)
        )
    
        # --- Step 3: Two bottom holes, through all ---
        result = (
            result
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .pushPoints([
                (0.0, r_bot_outer),
                (0.0, -r_bot_inner),
            ])
            .hole(hole_d)
        )
    
        # --- Step 4: Rotate and translate for proper orientation ---
        # rotateX(90): (x,y,z) -> (x, -z, y)
        tx, ty, tz = 1.0, 2.0, 3.0
        result = result.rotate((0, 0, 0), (1, 0, 0), 90).translate((tx, ty, tz))
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # After rotation about X by 90 deg:
        assert abs(bb.xlen - cyl_d) < TOL, f"BB X length: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_h) < TOL, f"BB Y length: expected {cyl_h}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_d) < TOL, f"BB Z length: expected {cyl_d}, got {bb.zlen}"
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Must have end planar faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (ends), got {plane_faces}"
    
        # Should still have at least one cylindrical face (OD remnants and/or hole cylinders)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1, got {cyl_faces}"
    
        # Volume sanity: non-zero, less than base cylinder volume
        base_vol = math.pi * (cyl_r ** 2) * cyl_h
        actual_vol = solid.Volume()
        assert actual_vol > base_vol * 1e-4, f"Volume: expected > {base_vol*1e-4}, got {actual_vol}"
        assert actual_vol < base_vol * (1 - 1e-6), f"Volume: expected < {base_vol}, got {actual_vol}"
    
        # Bounding box center expectations after rotateX(90) and translate:
        # Original z range: [0,h] -> y range: [-h,0] -> after translate: [ty-h, ty]
        expected_bb_center_y = ty - cyl_h / 2.0
        bb_center = solid.CenterOfBoundBox()
        assert abs(bb_center.x - tx) < TOL, f"BB center X: expected {tx}, got {bb_center.x}"
        assert abs(bb_center.z - tz) < TOL, f"BB center Z: expected {tz}, got {bb_center.z}"
        assert abs(bb_center.y - expected_bb_center_y) < TOL, (
            f"BB center Y: expected {expected_bb_center_y}, got {bb_center.y}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00521230/gpt_generated.stl')
