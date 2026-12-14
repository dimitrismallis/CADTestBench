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
        # Main rectangle parameters
        rect_length = 160.0   # long dimension
        rect_width  = 20.0    # short dimension
        rect_height = 4.0     # extrusion height (small amount)
    
        # Small square tab parameters
        tab_width  = rect_width          # same width as rectangle = 20mm
        tab_length = rect_length / 16.0  # 1/16 of rectangle length = 10mm
        tab_height = rect_height / 3.0   # 1/3 of extrusion height ≈ 1.333mm
    
        # Build the main rectangular body
        main_body = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(rect_height)
        )
    
        # The main body is centered at origin, so it spans:
        # X: -80 to +80, Y: -10 to +10, Z: 0 to 4
    
        # Tab on the +X end (right short edge), centered on that edge
        # Tab extends from x=80 to x=80+10, centered in Y, at Z=0 to tab_height
        tab_right = (
            cq.Workplane("XY")
            .center(rect_length / 2.0 + tab_length / 2.0, 0)
            .rect(tab_length, tab_width)
            .extrude(tab_height)
        )
    
        # Tab on the -X end (left short edge), centered on that edge
        tab_left = (
            cq.Workplane("XY")
            .center(-(rect_length / 2.0 + tab_length / 2.0), 0)
            .rect(tab_length, tab_width)
            .extrude(tab_height)
        )
    
        # Combine all parts
        result = main_body.union(tab_right).union(tab_left)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00672272/gpt_generated.stl')
