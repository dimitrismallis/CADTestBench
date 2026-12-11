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
        # --- Parameters (picked to satisfy the requested ratios) ---
        H = 60.0                 # outer rectangle height (Y)
        W = 2.0 * H              # outer rectangle width (X) = 2*height
        D = 0.25 * H             # extrusion depth (Z) = 1/4*height
    
        hole_w = (5.0 / 12.0) * W     # each hole width in X
        hole_h = (7.0 / 10.0) * H     # each hole height in Y
    
        # Hole center positions (symmetric about vertical centerline x=0)
        x_offset = W * 0.25  # centers at +/- W/4
    
        # --- Step 1: Outer rectangle extruded ---
        result = cq.Workplane("XY").rect(W, H).extrude(D)
    
        # --- Step 2: Two symmetric rounded-rectangle holes (slot-shaped) cut through ---
        # slot2D(length, diameter): overall length along X, diameter along Y.
        assert hole_w >= hole_h, "Chosen proportions must keep slot2D valid (hole_w >= hole_h)."
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-x_offset, 0.0), (x_offset, 0.0)])
            .slot2D(hole_w, hole_h, angle=0)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 0.05
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - W) < TOL, f"Overall X (width): expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y (height): expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - D) < TOL, f"Overall Z (depth): expected {D}, got {bb.zlen}"
    
        # Center should remain centered in X/Y and at mid-thickness in Z
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z - D / 2.0) < TOL, (
            f"Center: expected ~(0,0,{D/2.0}), got ({c.x},{c.y},{c.z})"
        )
    
        # Face counts by type (deterministic for this model)
        n_planar = result.faces("%Plane").size()
        n_cyl = result.faces("%Cylinder").size()
        assert n_planar == 10, f"Planar face count: expected 10, got {n_planar}"
        assert n_cyl == 4, f"Cylindrical face count (rounded hole walls): expected 4, got {n_cyl}"
    
        # Volume check (outer box minus two slot volumes)
        outer_vol = W * H * D
        slot_area = (hole_w - hole_h) * hole_h + math.pi * (hole_h / 2.0) ** 2
        expected_vol = outer_vol - 2.0 * slot_area * D
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Robust hole existence checks using point containment:
        # - Points at each hole center (mid-thickness) must be OUTSIDE the solid (in void).
        # - A point in the web between holes must be INSIDE the solid.
        z_mid = D / 2.0
        for x in (-x_offset, x_offset):
            inside_at_hole = solid.isInside((x, 0.0, z_mid), tolerance=1e-6)
            assert inside_at_hole is False, (
                f"Void check at hole center x={x}: expected isInside=False (void), got {inside_at_hole}"
            )
    
        # Between holes (x=0) should be solid material, since hole half-length is hole_w/2.
        # Ensure chosen x_probe is not accidentally in either slot: use x=0.
        inside_between = solid.isInside((0.0, 0.0, z_mid), tolerance=1e-6)
        assert inside_between is True, (
            f"Web check between holes at x=0: expected isInside=True (solid), got {inside_between}"
        )
    
        # Also confirm there is still material near the outer wall:
        inside_near_wall = solid.isInside((W/2.0 - 1.0, 0.0, z_mid), tolerance=1e-6)
        assert inside_near_wall is True, (
            f"Outer wall check near x={W/2.0 - 1.0}: expected isInside=True, got {inside_near_wall}"
        )
    
        # One solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997878/gpt_generated.stl')
