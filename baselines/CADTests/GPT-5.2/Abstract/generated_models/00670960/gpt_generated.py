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
        # --- Parameters (mm) ---
        # Rectangle: close to square
        rect_L = 60.0   # along X
        rect_W = 54.0   # along Y (shorter side)
    
        # Trapezium sizing rules
        trap_base_long = (2.0 / 3.0) * rect_W  # about 2/3 of rectangle shorter side
    
        # Make trapezium slim; with base angle ~45°:
        # For an isosceles trapezoid with 45° base angles:
        # height h = (base_long - base_short)/2  => base_short = base_long - 2h
        target_side = trap_base_long / 10.0
        trap_h = 0.85 * target_side
        base_delta = 2.0 * trap_h
        trap_base_short = trap_base_long - base_delta
        if trap_base_short <= 0:
            trap_h = 0.4 * target_side
            base_delta = 2.0 * trap_h
            trap_base_short = max(1.0, trap_base_long - base_delta)
    
        trap_side = math.sqrt(trap_h**2 + (base_delta / 2.0) ** 2)
    
        # Placement: attach trapezium base to rectangle +Y edge, shift slightly to +X
        # Increase offset so that COM shift is measurable while still "marginal" relative to part size.
        x_offset = 8.0
        y_base = rect_W / 2.0
    
        thickness = 2.0
    
        # --- Step 1-3: Combined 2D sketch ---
        wp = cq.Workplane("XY")
    
        sketch = wp.rect(rect_L, rect_W)
    
        # Trapezium with long base at y=y_base
        xL0 = x_offset - trap_base_long / 2.0
        xR0 = x_offset + trap_base_long / 2.0
        xL1 = x_offset - trap_base_short / 2.0
        xR1 = x_offset + trap_base_short / 2.0
        y0 = y_base
        y1 = y_base + trap_h
    
        sketch = (
            sketch
            .moveTo(xL0, y0)
            .lineTo(xR0, y0)
            .lineTo(xR1, y1)
            .lineTo(xL1, y1)
            .close()
        )
    
        # --- Step 4: Extrude thin plate ---
        result = sketch.extrude(thickness)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_xlen = max(rect_L, trap_base_long)
        assert abs(bb.xlen - expected_xlen) < 0.5, (
            f"Overall X length: expected ~{expected_xlen:.2f}, got {bb.xlen:.2f}"
        )
    
        expected_ylen = rect_W + trap_h
        assert abs(bb.ylen - expected_ylen) < 0.5, (
            f"Overall Y length: expected ~{expected_ylen:.2f}, got {bb.ylen:.2f}"
        )
    
        assert abs(bb.zlen - thickness) < TOL, (
            f"Thickness (Z): expected {thickness:.2f}, got {bb.zlen:.2f}"
        )
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 8, f"Planar faces: expected >= 8, got {plane_faces}"
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        rect_area = rect_L * rect_W
        trap_area = (trap_base_long + trap_base_short) * 0.5 * trap_h
        expected_vol = (rect_area + trap_area) * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
        )
    
        assert (bb.ymax - rect_W / 2.0) > (0.8 * trap_h), (
            f"Trapezium protrusion in +Y: expected ymax-rect_W/2 > {0.8*trap_h:.2f}, got {bb.ymax - rect_W/2.0:.2f}"
        )
    
        cx = solid.Center().x
        assert cx > 0.20, f"Center X shift: expected > 0.20 due to +X trapezium offset, got {cx:.3f}"
        assert cx < 1.50, f"Center X shift: expected < 1.50 (still marginal), got {cx:.3f}"
    
        assert abs(trap_side - target_side) / target_side < 0.25, (
            f"Trapezium side length: expected ~{target_side:.2f} (base/10), got {trap_side:.2f}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670960/gpt_generated.stl')
