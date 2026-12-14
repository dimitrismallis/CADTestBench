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
        side = 100.0       # large square side length
        thickness = 6.0    # slight extrusion thickness
    
        # Right-triangle leg lengths (must be <= side)
        leg_x = 60.0
        leg_y = 60.0
    
        # --- Step 1: Large square, slightly extruded ---
        result = cq.Workplane("XY").rect(side, side).extrude(thickness)
    
        # --- Step 2: Cut out a large right triangle from bottom-right corner ---
        # Square is centered at origin: corners at (±side/2, ±side/2)
        # Bottom-right corner = ( side/2, -side/2 )
        x0 = side / 2.0
        y0 = -side / 2.0
    
        # Define a right triangle with right angle at (x0, y0), legs extending:
        # - in -X direction by leg_x
        # - in +Y direction by leg_y
        tri_pts = [(x0, y0), (x0 - leg_x, y0), (x0, y0 + leg_y)]
    
        result = (
            result
            .faces(">Z").workplane()
            .polyline(tri_pts).close()
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions should remain the same (cut is internal from a corner)
        assert abs(bb.xlen - side) < TOL, f"Overall X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y length: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        # Expected volume = square_prism - triangular_prism
        square_vol = side * side * thickness
        tri_area = 0.5 * leg_x * leg_y
        tri_vol = tri_area * thickness
        expected_vol = square_vol - tri_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Face sanity checks:
        # Top and bottom faces are planar; cut introduces one additional planar face (the slanted triangular cut face).
        # Total planar faces should be 7 for this shape (top, bottom, 4 sides, + 1 cut face).
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 7, f"Planar face count: expected 7, got {planar_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Point containment checks:
        # A point well inside the untouched area should be inside
        inside_pt = (-(side/4.0), 0.0, thickness/2.0)
        assert solid.isInside(inside_pt, tolerance=1e-6), (
            f"Containment: expected point {inside_pt} to be inside solid"
        )
    
        # A point near the removed bottom-right corner region should be outside
        # Choose point strictly inside the removed triangular prism region:
        # Use a point at (x0 - 5, y0 + 5) which lies within the right triangle if leg_x, leg_y > 5
        cut_pt = (x0 - 5.0, y0 + 5.0, thickness/2.0)
        assert not solid.isInside(cut_pt, tolerance=1e-6), (
            f"Containment: expected point {cut_pt} to be outside due to triangular cut"
        )
    
        # Check that the exact bottom-right corner vertex is removed (should be outside)
        corner_pt = (x0, y0, thickness/2.0)
        assert not solid.isInside(corner_pt, tolerance=1e-6), (
            f"Containment: expected bottom-right corner {corner_pt} to be outside after cut"
        )
    
        # Center of mass should shift away from the removed bottom-right corner:
        com = cq.Shape.centerOfMass(solid)
        assert com.x < TOL, f"Center of mass X: expected <~0 after removing +X corner, got {com.x}"
        assert com.y > -TOL, f"Center of mass Y: expected >~-0 after removing -Y corner, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00673788/gpt_generated.stl')
