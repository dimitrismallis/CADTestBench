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
        # Pentagon dimensions
        rect_width = 0.477273    # length of rectangle
        rect_height = 0.2727275  # height of rectangular part
        tri_height = 0.204545    # height of triangular part (base length of triangle = height of triangle portion)
        extrude_width = 0.75     # extrusion depth
    
        # Pentagon vertices (house shape):
        # 5 vertices forming a pentagon = rectangle bottom + triangle top
        # Bottom-left, Bottom-right, Top-right, Apex, Top-left
    
        apex_x = rect_width / 2
        apex_y = rect_height + tri_height
    
        # Build the pentagon profile using lineTo
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(rect_width, 0)
            .lineTo(rect_width, rect_height)
            .lineTo(apex_x, apex_y)
            .lineTo(0, rect_height)
            .close()
            .extrude(extrude_width)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670105/gpt_generated.stl')
