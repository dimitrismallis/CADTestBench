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
        # --- Parameters (units as given in prompt) ---
        width = 0.333333
        height = 0.083333
        length = 0.666667  # 0.75 - height
    
        # Leg thickness in the 2D L sketch is set to "height" per prompt wording.
        t = height
    
        # --- Step 1: Create 2D L sketch on XY ---
        # Outer rectangle: length (X) x width (Y)
        # Inner cutout rectangle: (length - t) x (width - t), positioned at top-right corner
        l_profile = (
            cq.Workplane("XY")
            .rect(length, width)
            .rect(length - t, width - t)  # concentric; we'll shift it to top-right then cut
        )
    
        # CadQuery's rect() makes both centered at origin; we need the inner one located at top-right.
        # Use Sketch API for explicit placement: outer at center, inner offset to +X,+Y.
        sk = (
            cq.Sketch()
            .rect(length, width)
            .rect(length - t, width - t, mode="s")
            .moved((t/2, t/2))  # this would move whole sketch; not desired
        )
    
        # The Sketch API .moved affects the entire sketch; instead build as two faces with local transforms.
        outer = cq.Sketch().rect(length, width)
        inner = cq.Sketch().rect(length - t, width - t).moved((t/2, t/2))  # still whole inner only
    
        # Combine: outer minus shifted inner
        l_sketch = outer.face(inner, mode="s")
    
        # --- Step 2: Extrude to create 3D bracket ---
        result = cq.Workplane("XY").placeSketch(l_sketch).extrude(height)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
    
        # Ensure single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Expected volume = (outer area - inner area) * extrusion height
        outer_area = length * width
        inner_area = (length - t) * (width - t)
        expected_vol = (outer_area - inner_area) * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face type checks: should be all planar (prismatic extrusion)
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all faces planar, got planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # Top and bottom faces should each be a single planar face
        assert result.faces(">Z").size() == 1, f"Top faces: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces: expected 1, got {result.faces('<Z').size()}"
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Sanity: bracket should not contain the top-right removed region center point
        # Point near top-right corner, inset by t/2 from both sides, at mid-height in Z.
        test_point_removed = (length/2 - t/2, width/2 - t/2, height/2)
        assert not solid.isInside(test_point_removed, tolerance=1e-9), (
            f"Cutout containment: expected point {test_point_removed} to be outside (in removed region), but it is inside"
        )
    
        # And it should contain a point in each leg:
        test_point_leg_x = (0.0, -width/2 + t/2, height/2)  # along bottom leg
        test_point_leg_y = (-length/2 + t/2, 0.0, height/2)  # along left leg
        assert solid.isInside(test_point_leg_x, tolerance=1e-9), (
            f"Leg containment: expected point {test_point_leg_x} inside bottom leg, but it is outside"
        )
        assert solid.isInside(test_point_leg_y, tolerance=1e-9), (
            f"Leg containment: expected point {test_point_leg_y} inside left leg, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00996329/gpt_generated.stl')
