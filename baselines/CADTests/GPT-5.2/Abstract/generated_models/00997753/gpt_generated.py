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
        outer_side = 100.0   # overall outside width/length
        outer_r = 10.0       # outer corner radius (2D)
        height = 30.0        # mold height
    
        wall = 5.0           # wall thickness per side
        inner_side = outer_side - 2.0 * wall
        inner_r = max(outer_r - wall, 2.0)
    
        # Helper: make a rounded square wire/face by offsetting a square by the corner radius.
        # Start with a sharp-corner square of side (side - 2*r) then offset outward by r with arcs.
        def rounded_square_profile(wp: cq.Workplane, side: float, r: float) -> cq.Workplane:
            assert side > 2 * r, "side must be > 2*r to create rounded square by offset"
            return wp.rect(side - 2 * r, side - 2 * r).offset2D(r, kind="arc")
    
        # --- Step 1: Outer rounded square sketch, extrude up to height ---
        result = rounded_square_profile(cq.Workplane("XY"), outer_side, outer_r).extrude(height)
    
        # --- Step 2: Inner rounded square sketch on top face, cut down full height ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
        )
        result = rounded_square_profile(result, inner_side, inner_r).cutThruAll()
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: outer dimensions and height
        assert abs(bb.xlen - outer_side) < TOL, f"Overall X: expected {outer_side}, got {bb.xlen}"
        assert abs(bb.ylen - outer_side) < TOL, f"Overall Y: expected {outer_side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Center of mass should be centered in X/Y
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
        assert (0 < com.z < height), f"Center of mass Z: expected between 0 and {height}, got {com.z}"
    
        # Volume check with rounded-rectangle formula
        def rounded_rect_area(w, h, r):
            return w * h - (4.0 - math.pi) * (r ** 2)
    
        outer_area = rounded_rect_area(outer_side, outer_side, outer_r)
        inner_area = rounded_rect_area(inner_side, inner_side, inner_r)
        expected_vol = (outer_area - inner_area) * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Cylindrical faces due to rounded corners (outer + inner)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 8, f"Cylindrical faces: expected at least 8, got {cyl_faces}"
    
        # Open top cavity check: point near top center should be void (outside material)
        test_point_void = (0.0, 0.0, height - 1.0)
        assert not solid.isInside(test_point_void, tolerance=1e-6), (
            f"Void check: expected point {test_point_void} outside material, but it is inside"
        )
        # Wall material check
        test_point_wall = (outer_side / 2 - wall / 2, 0.0, height - 1.0)
        assert solid.isInside(test_point_wall, tolerance=1e-6), (
            f"Wall check: expected point {test_point_wall} inside material, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997753/gpt_generated.stl')
