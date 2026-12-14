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
        # Rectangle: long side twice short side
        rect_L = 80.0  # along X
        rect_W = 40.0  # along Y
    
        # Right trapezoid attached to +X end of rectangle.
        # Longer base coincident with rectangle short end (same width in Y).
        trap_base_long = rect_W          # along Y at attachment
        trap_base_short = 22.0           # along Y at far end
        trap_len = 30.0                  # along X extension
    
        height = 20.0                    # extrusion in +Z
    
        # Derived: keep symmetry about X axis? We'll keep the whole profile symmetric about X axis (Y centered)
        y0 = -rect_W / 2
        y1 = rect_W / 2
        # At far end of trapezoid (x = rect_L/2 + trap_len), y extents shrink to +/- trap_base_short/2
        ys0 = -trap_base_short / 2
        ys1 = trap_base_short / 2
    
        # --- Step 1: Create combined 2D profile (rectangle + right trapezoid) ---
        # Build as a single closed wire to avoid union issues.
        # Rectangle spans x in [-rect_L/2, +rect_L/2]
        x_left = -rect_L / 2
        x_attach = rect_L / 2
        x_right = x_attach + trap_len
    
        # Profile points, CCW:
        pts = [
            (x_left, y0),        # bottom-left of rectangle
            (x_attach, y0),      # bottom-right of rectangle (attachment corner)
            (x_right, ys0),      # bottom-right of trapezoid (slanted bottom edge)
            (x_right, ys1),      # top-right of trapezoid (vertical edge -> makes it a right trapezoid)
            (x_attach, y1),      # top-right of rectangle (attachment corner)
            (x_left, y1),        # top-left of rectangle
        ]
    
        profile = (
            cq.Workplane("XY")
            .moveTo(*pts[0])
            .lineTo(*pts[1])
            .lineTo(*pts[2])
            .lineTo(*pts[3])
            .lineTo(*pts[4])
            .lineTo(*pts[5])
            .close()
        )
    
        # --- Step 2: Extrude into 3D solid ---
        result = profile.extrude(height)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall dimensions
        exp_x = rect_L + trap_len
        exp_y = rect_W
        exp_z = height
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z: expected {exp_z}, got {bb.zlen}"
    
        # Should be exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # All faces should be planar (extrusion of a polygon)
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all planar; planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # Expect 2 horizontal faces (top and bottom)
        assert result.faces("|Z").size() == 2, f"Horizontal faces (|Z): expected 2, got {result.faces('|Z').size()}"
    
        # Expect 6 vertical side faces (polygon has 6 edges)
        assert result.faces("#Z").size() == 6, f"Vertical faces (#Z): expected 6, got {result.faces('#Z').size()}"
    
        # Volume check: volume = area(profile) * height.
        # Area = rectangle + trapezoid (with bases along Y, length along X).
        rect_area = rect_L * rect_W
        trap_area = trap_len * (trap_base_long + trap_base_short) / 2.0
        exp_vol = (rect_area + trap_area) * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 1e-6, (
            f"Volume: expected {exp_vol}, got {actual_vol}"
        )
    
        # Centering/symmetry about Y=0 expected, so COM y should be ~0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < TOL, f"COM Y: expected ~0 (symmetry), got {com.y}"
    
        # Ensure trapezoid narrowing exists: point near far-right top corner should be inside,
        # while point near far-right at full rectangle width should be outside.
        # Choose z midway.
        zmid = height / 2
        inside_pt = (x_right - 1.0, ys1 - 1.0, zmid)
        outside_pt = (x_right - 1.0, y1 - 1.0, zmid)  # would be inside if width stayed rect_W
        assert solid.isInside(inside_pt, tolerance=1e-6), f"Containment: expected inside at {inside_pt}"
        assert not solid.isInside(outside_pt, tolerance=1e-6), f"Containment: expected outside at {outside_pt}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00675498/gpt_generated.stl')
