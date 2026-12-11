import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        W = 20.0          # width of the thin rectangle
        h_rect = W / 20   # height of rectangle = 1.0
        s1 = W / 2        # side of first square = 10.0
        s2 = s1 - 1.0     # side of second square (just smaller) = 9.0
        depth = 20 * W    # extrusion depth = 400.0
    
        # Key coordinates:
        # Rectangle: x from 0 to W, y from 0 to h_rect
        # Square 1: x from W/2 to W, y from h_rect to h_rect + s1
        # Square 2: x from W - s2 to W, y from h_rect + s1 to h_rect + s1 + s2
    
        x0 = 0.0
        x1 = W / 2        # center of rectangle = left edge of square 1
        x2 = W - s2       # left edge of square 2
        x3 = W            # right edge of everything
    
        y0 = 0.0
        y1 = h_rect                # top of rectangle = bottom of square 1
        y2 = h_rect + s1           # top of square 1 = bottom of square 2
        y3 = h_rect + s1 + s2      # top of square 2
    
        # Closed profile (counter-clockwise or clockwise, CadQuery handles both)
        # Tracing the outline:
        # (0,0) -> (W,0) -> (W, y3) -> (x2, y3) -> (x2, y2) -> (x1, y2) -> (x1, y1) -> (0, y1) -> (0,0)
    
        result = (
            cq.Workplane("XY")
            .moveTo(x0, y0)
            .lineTo(x3, y0)
            .lineTo(x3, y3)
            .lineTo(x2, y3)
            .lineTo(x2, y2)
            .lineTo(x1, y2)
            .lineTo(x1, y1)
            .lineTo(x0, y1)
            .close()
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997040/gpt_generated.stl')
