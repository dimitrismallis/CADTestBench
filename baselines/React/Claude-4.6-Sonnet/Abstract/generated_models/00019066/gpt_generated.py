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
        width = 20.0       # rectangle width
        length = 30.0      # rectangle length (~1.5x width)
        base_height = 2.0  # marginal extrusion height
    
        rod_w = 2.0        # rod cross-section width
        rod_l = 2.0        # rod cross-section length
        rod_h = 3 * length # rod height = 3x the length of rectangle = 90mm
    
        # Create the base rectangle (centered at origin)
        base = cq.Workplane("XY").box(length, width, base_height)
    
        # Corner position: one corner of the rectangle
        # Since box is centered, corners are at (±length/2, ±width/2)
        # Pick the corner at (+length/2, +width/2)
        corner_x = length / 2 - rod_l / 2   # offset inward by half rod size so rod sits at corner
        corner_y = width / 2 - rod_w / 2
    
        # Create the rod starting from the top of the base
        rod = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(corner_x, corner_y, base_height / 2))
            .box(rod_l, rod_w, rod_h, centered=(True, True, False))
        )
    
        # Combine base and rod
        result = base.union(rod)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00019066/gpt_generated.stl')
