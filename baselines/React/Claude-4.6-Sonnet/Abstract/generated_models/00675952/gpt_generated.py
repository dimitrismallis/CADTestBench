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
        # Trapezoid parameters
        bottom_width = 60   # width of the bottom edge
        top_width = 40      # width of the top edge
        trap_height = 30    # height of the trapezoid (in 2D)
        extrude_depth = 20  # depth of extrusion
    
        # Calculate x offsets for the trapezoid vertices
        # Bottom edge centered at origin: from -30 to +30
        # Top edge centered at origin: from -20 to +20
        half_bottom = bottom_width / 2
        half_top = top_width / 2
    
        # Define trapezoid vertices (going around counterclockwise)
        # Bottom-left, Bottom-right, Top-right, Top-left
        pts = [
            (-half_bottom, 0),
            ( half_bottom, 0),
            ( half_top,    trap_height),
            (-half_top,    trap_height),
        ]
    
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00675952/gpt_generated.stl')
