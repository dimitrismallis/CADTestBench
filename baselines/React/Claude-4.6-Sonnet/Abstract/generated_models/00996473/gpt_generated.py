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
        length = 80.0   # long dimension
        width = 30.0    # short dimension
        height = 5.0    # small extrusion height
        hole_diameter = 4.0
    
        # Triangular formation: one hole at top-center, two holes at bottom-left and bottom-right
        # Triangle centered on the rectangle
        tri_cx = 0.0
        tri_cy = 0.0
        tri_offset_x = 12.0
        tri_offset_y = 8.0
    
        # Three hole positions forming a triangle
        hole_positions = [
            (tri_cx, tri_cy + tri_offset_y),           # top center
            (tri_cx - tri_offset_x, tri_cy - tri_offset_y),  # bottom left
            (tri_cx + tri_offset_x, tri_cy - tri_offset_y),  # bottom right
        ]
    
        # Create the rectangular base
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        # Add three holes in triangular formation on the top face
        result = (
            result
            .faces(">Z")
            .workplane()
            .pushPoints(hole_positions)
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00996473/gpt_generated.stl')
