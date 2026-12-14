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
        # --- Parameters ---
        side = 40.0        # square side length (also the two right-angle legs of the triangle)
        thickness = 5.0    # small extrusion amount
    
        # Square centered at origin: x,y in [-side/2, side/2]
        # Triangle attached to top edge of square (y=+side/2):
        # Right angle at the top-left corner of the square: (-side/2, +side/2)
        # Legs: along +X (length=side) and along +Y (length=side)
        pts_tri = [
            (-side/2,  side/2),   # right-angle corner (shared with square's top-left)
            ( side/2,  side/2),   # along top edge of square (leg length = side)
            (-side/2,  side/2+side)  # vertical leg length = side
        ]
    
        profile = (
            cq.Workplane("XY")
            .rect(side, side)              # square
            .moveTo(*pts_tri[0])           # start triangle at shared corner
            .lineTo(*pts_tri[1])
            .lineTo(*pts_tri[2])
            .close()
            .combine()                     # make a single, combined wire/face
        )
    
        result = profile.extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672359/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672359/gpt_generated.step')
