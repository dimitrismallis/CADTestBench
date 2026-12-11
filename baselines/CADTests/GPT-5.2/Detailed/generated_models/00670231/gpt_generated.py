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
        L = 0.9   # X length
        W = 1.5   # Y width
        H = 0.75  # Z height
    
        hole_d = 0.45
        hole_r = hole_d / 2.0
        hole_x_offset = -0.075  # toward left (-X) from center
        hole_y_offset = 0.0
    
        # --- Step 1: Create the rectangular prism by extruding a rectangle ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 2: Add the circular through-hole, slightly offset toward the left side ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(hole_x_offset, hole_y_offset)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box (should remain the block extents)
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Single solid expected
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: box minus through-cylinder
        expected_vol = (L * W * H) - (math.pi * (hole_r ** 2) * H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol} (abs diff {abs(actual_vol-expected_vol)})"
        )
    
        # Hole should create exactly one cylindrical face (the inside of the hole)
        cyl_faces = result.faces("%Cylinder")
        assert cyl_faces.size() == 1, f"Cylindrical faces: expected 1 (hole wall), got {cyl_faces.size()}"
    
        # Verify hole axis location and diameter using cylindrical face bounding box
        cyl_face = cyl_faces.val()
        cbb = cyl_face.CenterOfBoundBox()
        assert abs(cbb.x - hole_x_offset) < 5e-3, (
            f"Hole X offset: expected {hole_x_offset}, got {cbb.x}"
        )
        assert abs(cbb.y - hole_y_offset) < 5e-3, (
            f"Hole Y offset: expected {hole_y_offset}, got {cbb.y}"
        )
    
        fbb = cyl_face.BoundingBox()
        # For a vertical cylindrical face, xlen and ylen should both be ~hole_d
        assert abs(fbb.xlen - hole_d) < 5e-3, f"Hole diameter (via cyl face bb.xlen): expected {hole_d}, got {fbb.xlen}"
        assert abs(fbb.ylen - hole_d) < 5e-3, f"Hole diameter (via cyl face bb.ylen): expected {hole_d}, got {fbb.ylen}"
        assert abs(fbb.zlen - H) < 5e-3, f"Hole height (via cyl face bb.zlen): expected {H}, got {fbb.zlen}"
    
        # Robust through-hole/material checks with isInside:
        # - Along hole axis at mid-height should be void (not inside material)
        p_void = (hole_x_offset, hole_y_offset, H / 2.0)
        assert not solid.isInside(p_void, tolerance=1e-6), (
            f"Void containment: expected point {p_void} to be outside material (in hole), but isInside returned True"
        )
    
        # - A point slightly outside the hole radius should still be material
        # Choose +X direction from hole center, staying well within outer block.
        eps = 0.02
        p_mat = (hole_x_offset + hole_r + eps, hole_y_offset, H / 2.0)
        # Ensure the chosen point is indeed within the block XY extents to avoid edge ambiguity
        assert abs(p_mat[0]) < (L / 2.0 - 1e-6) and abs(p_mat[1]) < (W / 2.0 - 1e-6), (
            f"Material test point not inside block footprint: point {p_mat}, block half-dims {(L/2.0, W/2.0)}"
        )
        assert solid.isInside(p_mat, tolerance=1e-6), (
            f"Material containment: expected point {p_mat} to be inside material (outside hole), but isInside returned False"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670231/gpt_generated.stl')
