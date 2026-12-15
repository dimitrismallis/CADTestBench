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
        outer_len = 0.1875   # X
        outer_wid = 0.1875   # Y
        height = 0.75        # Z (before rotation)
        pad = 0.014063       # wall thickness on each side
    
        inner_len = outer_len - 2 * pad
        inner_wid = outer_wid - 2 * pad
        assert inner_len > 0 and inner_wid > 0, "Padding too large; inner dimensions must remain positive."
    
        # --- Step 1: Outer rectangular prism (centered on origin) ---
        result = cq.Workplane("XY").box(outer_len, outer_wid, height, centered=True)
    
        # --- Step 2: Cut inner void through entire height to create pipe ---
        # Use a through-all cut from the top face for robustness.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(inner_len, inner_wid)
            .cutThruAll()
        )
    
        # --- Step 3: Rotate 90 degrees about global X-axis ---
        # Rotating swaps Y and Z extents (up to sign).
        result = result.rotate((0, 0, 0), (1, 0, 0), 90)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # After rotation about X: X stays outer_len, Y becomes height, Z becomes outer_wid
        assert abs(bb.xlen - outer_len) < TOL, f"BB X length: expected {outer_len}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"BB Y length (rotated from height): expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - outer_wid) < TOL, f"BB Z length (rotated from width): expected {outer_wid}, got {bb.zlen}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: outer - inner (inner cut goes full height)
        outer_vol = outer_len * outer_wid * height
        inner_vol = inner_len * inner_wid * height
        expected_vol = outer_vol - inner_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-3), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Geometry/topology sanity checks:
        # No cylindrical faces expected in a purely rectangular pipe
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Planar faces: rectangular tube should have planar faces only.
        plane_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert plane_faces == total_faces, f"All faces planar: expected {total_faces}, got planar {plane_faces}"
    
        # For a rectangular tube cut through: expect 10 planar faces (6 outer + 4 inner side walls)
        # (No inner end faces because the void is open through the ends.)
        assert total_faces == 10, f"Face count: expected 10, got {total_faces}"
    
        # Center of mass should remain at origin due to symmetry and centered construction + rotation about origin
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected near (0,0,0), got ({com.x},{com.y},{com.z})"
        )
    
        # Spot-check that a point inside the void is not inside the solid, and a point in the wall is inside.
        # After rotation, tube axis is along global Y (height maps to Y).
        # Choose y=0, and test near center: should be hollow.
        assert not solid.isInside((0, 0, 0), tolerance=1e-9), (
            "Void check: expected origin to be in the hollow region (not inside solid), but it is inside."
        )
        # Choose a point within the wall near +X outer surface but not outside:
        wall_pt = (outer_len/2 - pad/2, 0, 0)
        assert solid.isInside(wall_pt, tolerance=1e-9), (
            f"Wall check: expected point {wall_pt} to be inside solid wall, but it is not."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670256/gpt_generated.stl')
