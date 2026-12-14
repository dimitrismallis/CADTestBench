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
        # Main dimensions
        outer_size = 0.830095
        outer_height = 0.1703531
        inner_size = 0.676879
        inner_depth = 0.105467
        center_hole_dia = 0.327945
        center_hole_height = 0.105467
        corner_hole_dia = 0.25606
        corner_hole_height = 0.094448
    
        # Create main square block
        result = cq.Workplane("XY").rect(outer_size, outer_size).extrude(outer_height)
    
        # Hollow out with inner square (cut from top)
        result = result.faces(">Z").workplane().rect(inner_size, inner_size).cutBlind(-inner_depth)
    
        # Add center hole (extruded from bottom)
        result = result.faces("<Z").workplane().circle(center_hole_dia/2).extrude(center_hole_height)
    
        # Calculate positions for corner holes (offset from center)
        corner_offset = (outer_size - corner_hole_dia)/2 - 0.01  # Slightly inset from edge
        corner_positions = [
            (corner_offset, corner_offset),
            (corner_offset, -corner_offset),
            (-corner_offset, corner_offset),
            (-corner_offset, -corner_offset)
        ]
    
        # Add four corner holes (extruded from top)
        result = result.faces(">Z").workplane().pushPoints(corner_positions).circle(corner_hole_dia/2).extrude(-corner_hole_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00852000/gpt_generated.stl')
