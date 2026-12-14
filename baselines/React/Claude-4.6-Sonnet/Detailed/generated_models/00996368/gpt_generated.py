import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        rect_width = 0.399631
        rect_height = 0.091591
        extrude_depth = 0.133054
    
        semi_hex_length = rect_width * (2.0 / 3.0)  # ~0.266421
        W = 0.188808  # max width of semi-hex (extends outward/downward)
        L = semi_hex_length
    
        # Semi-hexagon vertices (4-point shape, attached to bottom edge of rectangle):
        # p0 = (0, 0)
        # p1 = (L/4, -W)
        # p2 = (3*L/4, -W)
        # p3 = (L, 0)
    
        # Build closed profile as a wire
        # Trace the outline of the combined shape:
        # Start at (0, 0), go through semi-hex points, then along bottom edge remainder,
        # up the right side, along top, down left side, close.
    
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(L / 4, -W)
            .lineTo(3 * L / 4, -W)
            .lineTo(L, 0)
            .lineTo(rect_width, 0)
            .lineTo(rect_width, rect_height)
            .lineTo(0, rect_height)
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00996368/gpt_generated.stl')
