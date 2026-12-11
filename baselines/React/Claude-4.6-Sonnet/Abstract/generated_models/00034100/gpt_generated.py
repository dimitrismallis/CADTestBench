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
        rect_length = 60.0   # along X
        rect_width  = 30.0   # along Y (shorter dimension)
        rect_height = 20.0   # extrusion height (Z)
    
        hole_radius = 8.0    # circular hole radius
        slit_width  = 0.8    # thin slit width (wire-cutter style)
    
        # Step 1: Create the rectangular block
        block = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(rect_height)
        )
    
        # Step 2: Create the circular hole at the midpoint of the rectangle
        # The circle is centered at (0, 0) — the midpoint of the rectangle
        # Cut through the full height
        block = (
            block
            .faces(">Z")
            .workplane()
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # Step 3: Create a thin slit from the top of the circular hole
        # to the shorter edge of the rectangle.
        # The shorter edges are at x = ±rect_length/2 = ±30
        # The slit goes from x = hole_radius to x = rect_length/2 (the +X shorter edge)
        # Slit is centered at y=0, width = slit_width, full height
    
        slit_start_x = hole_radius          # starts at edge of circle
        slit_end_x   = rect_length / 2.0   # ends at shorter edge
        slit_length  = slit_end_x - slit_start_x
        slit_center_x = (slit_start_x + slit_end_x) / 2.0
    
        block = (
            block
            .faces(">Z")
            .workplane()
            .center(slit_center_x, 0)
            .rect(slit_length, slit_width)
            .cutThruAll()
        )
    
        return block
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00034100/gpt_generated.stl')
