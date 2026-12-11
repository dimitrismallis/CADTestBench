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
        # Outer trapezoid dimensions
        length = 0.75
        width = 0.340821
        height = 0.031444
        right_margin = 0.16366
        left_margin = 0.117823
        offset = 0.047166
    
        # Outer trapezoid vertices (bottom-left, bottom-right, top-right, top-left)
        outer_pts = [
            (0.0, 0.0),
            (length, 0.0),
            (length - right_margin, width),
            (left_margin, width),
        ]
    
        # Inner trapezoid vertices (offset inward)
        inner_pts = [
            (offset, offset),
            (length - offset, offset),
            (length - right_margin - offset, width - offset),
            (left_margin + offset, width - offset),
        ]
    
        # Create the outer trapezoid as a wire/face
        outer_wire = (
            cq.Workplane("XY")
            .moveTo(outer_pts[0][0], outer_pts[0][1])
            .lineTo(outer_pts[1][0], outer_pts[1][1])
            .lineTo(outer_pts[2][0], outer_pts[2][1])
            .lineTo(outer_pts[3][0], outer_pts[3][1])
            .close()
        )
    
        # Extrude the outer trapezoid
        solid = outer_wire.extrude(height)
    
        # Create the inner trapezoid hole using Sketch API
        inner_wire = (
            cq.Workplane("XY")
            .moveTo(inner_pts[0][0], inner_pts[0][1])
            .lineTo(inner_pts[1][0], inner_pts[1][1])
            .lineTo(inner_pts[2][0], inner_pts[2][1])
            .lineTo(inner_pts[3][0], inner_pts[3][1])
            .close()
        )
    
        # Cut the inner trapezoid through the solid
        result = solid.cut(inner_wire.extrude(height))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00985482/gpt_generated.stl')
