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
        # Part 1: Base rectangle
        base_length = 1.40217
        base_width = 0.062517
        base_height = 0.75
    
        # Part 2: Second rectangle (on top of base)
        rect2_length = 1.27174
        rect2_width = 0.103421
        rect2_height = 0.75
    
        # Part 3: Trapezoid (on top of second rectangle)
        trap_base = 1.33696
        trap_top = trap_base - 0.05  # slightly smaller than base
        trap_height = 0.75
        trap_angle = 72  # degrees (angle at base corners)
    
        # Calculate Z positions for stacking
        base_z = base_height / 2
        rect2_z = base_height + rect2_height / 2
        trap_z = base_height + rect2_height + trap_height / 2
    
        # Create base rectangle
        base = (
            cq.Workplane("XY")
            .box(base_length, base_width, base_height, centered=True)
        )
    
        # Create second rectangle, centered, on top of base
        rect2 = (
            cq.Workplane("XY")
            .box(rect2_length, rect2_width, rect2_height, centered=True)
            .translate((0, 0, rect2_z - base_z))
        )
    
        # Create trapezoid sketch
        # The trapezoid is centered on XY, with base at y = -trap_height/2, top at y = +trap_height/2
        half_base = trap_base / 2
        half_top = trap_top / 2
        half_trap_height = trap_height / 2
    
        # Trapezoid points (clockwise from bottom left)
        pts = [
            (-half_base, -half_trap_height),
            (half_base, -half_trap_height),
            (half_top, half_trap_height),
            (-half_top, half_trap_height),
        ]
    
        trap_sketch = (
            cq.Sketch()
            .segment(pts[0], pts[1])
            .segment(pts[1], pts[2])
            .segment(pts[2], pts[3])
            .segment(pts[3], pts[0])
            .assemble()
        )
    
        trapezoid = (
            cq.Workplane("XY")
            .placeSketch(trap_sketch)
            .extrude(trap_height)
            .translate((0, 0, trap_z - base_z))
        )
    
        # Combine all parts
        result = base.union(rect2).union(trapezoid)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00009843/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00009843/gpt_generated.step')
