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
        # Parameters
        square_size = 60.0          # central square: X and Y size
        height = 12.0               # extrusion height magnitude
        side_frac = 1.0 / 5.0       # side rectangles are ~1/5 of square width
        side_w = square_size * side_frac
    
        # Central square extruded +Z (from XY plane)
        base = cq.Workplane("XY").rect(square_size, square_size).extrude(height)
    
        # Two side rectangles, attached left & right, same Y-length as square
        # Extrude in opposite direction (-Z), and union into the solid.
        # Positions: centered at x = ±(square_size/2 + side_w/2)
        x_off = square_size / 2.0 + side_w / 2.0
    
        sides = (
            cq.Workplane("XY")
            .pushPoints([(-x_off, 0.0), (x_off, 0.0)])
            .rect(side_w, square_size)
            .extrude(-height)  # opposite direction from the main square
        )
    
        final_result = base.union(sides)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520130/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520130/gpt_generated.step')
