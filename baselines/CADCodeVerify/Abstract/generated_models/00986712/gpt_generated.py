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
        length = 80.0   # long side of rectangle
        width = 40.0    # short side
        height = 8.0    # extrusion height
        fillet_r = 10.0 # fillet radius for corners
        hole_d = 6.0    # diameter of holes
        hole_offset_x = 12.0  # distance from long edge to hole center (from left)
        hole_offset_y = 8.0   # distance from short edge to hole center (from bottom)
    
        # 1. Sketch rectangle and fillet two corners on the same long edge (left edge)
        # Rectangle centered at (0,0), so left edge is at x = -length/2
        s = (
            cq.Sketch()
            .rect(length, width)
            # Select bottom-left and top-left vertices for fillet
            .vertices(lambda v: abs(v.x + length/2) < 1e-6 and (abs(v.y + width/2) < 1e-6 or abs(v.y - width/2) < 1e-6))
            .fillet(fillet_r)
        )
    
        # 2. Extrude the sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(height)
    
        # 3. Add two holes near the filleted corners (bottom-left and top-left)
        # Calculate positions: left edge is at x = -length/2, y = -width/2 (bottom) and y = +width/2 (top)
        hole_positions = [
            (-length/2 + hole_offset_x, -width/2 + hole_offset_y),  # near bottom-left
            (-length/2 + hole_offset_x,  width/2 - hole_offset_y),  # near top-left
        ]
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(hole_positions)
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00986712/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00986712/gpt_generated.step')
