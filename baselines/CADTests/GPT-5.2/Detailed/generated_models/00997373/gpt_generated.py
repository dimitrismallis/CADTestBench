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
        L = 1.5
        W = 0.016304
        H = 1.22283
    
        hole_d = 0.130435
        hole_r = hole_d / 2.0
    
        first_from_left = 0.433378
        spacing = 0.195652
        n_holes = 3
    
        # Centered through the width (Y)
        y_pos = 0.0
    
        # Hole centers along X measured from left edge
        x_left = -L / 2.0
        x0 = x_left + first_from_left
        x_centers = [x0 + i * spacing for i in range(n_holes)]
    
        # --- Step 1: Base rectangular solid ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Cut three through-holes along Z ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x, y_pos) for x in x_centers])
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-4
        shape = result.val()
        bb = shape.BoundingBox()
    
        # Overall dimensions (bounding box should remain base dims)
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # With diameter >> width, each hole will sever the bar; expect 4 disconnected solids.
        n_solids = result.solids().size()
        assert n_solids == n_holes + 1, f"Solids: expected {n_holes + 1}, got {n_solids}"
    
        # Cylindrical faces: may be split because they open to the sides, but should be at least 3
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= n_holes, f"Cylindrical faces: expected >= {n_holes}, got {cyl_faces}"
    
        # X positioning checks
        expected_x0 = -L / 2.0 + first_from_left
        assert abs(x_centers[0] - expected_x0) < TOL, (
            f"First hole X center: expected {expected_x0}, got {x_centers[0]}"
        )
        for i in range(1, n_holes):
            dx = x_centers[i] - x_centers[i - 1]
            assert abs(dx - spacing) < TOL, (
                f"Hole spacing dx between {i-1} and {i}: expected {spacing}, got {dx}"
            )
    
        # Y centering check
        assert abs(y_pos) < TOL, f"Hole Y center: expected 0.0, got {y_pos}"
    
        # Verify each hole actually creates void at its axis at mid-height:
        # Must be outside the overall shape (compound of solids).
        z_mid = 0.0
        for i, x in enumerate(x_centers):
            axis_pt = (x, y_pos, z_mid)
            assert not shape.isInside(axis_pt, tolerance=1e-7), (
                f"Hole {i} void check: expected axis point {axis_pt} to be outside (in hole), but it is inside"
            )
    
        # Volume check: should be less than base volume
        base_vol = L * W * H
        actual_vol = shape.Volume()
        assert actual_vol < base_vol, f"Volume: expected < base volume {base_vol:.9f}, got {actual_vol:.9f}"
        assert actual_vol > 0.1 * base_vol, (
            f"Volume: expected not extremely small; expected > {0.1*base_vol:.9f}, got {actual_vol:.9f}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997373/gpt_generated.stl')
