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
        width = 90.0
        height = width * 2 / 3      # 60.0
        square_side = width / 3     # 30.0
    
        # Rectangle base: centered at (0,0)
        rect_sk = cq.Sketch().rect(width, height)
    
        # Square cutout: 
        # - Top edge coincident with center of rectangle's top edge (y = +height/2)
        # - Centered horizontally (x = 0)
        # - Extends downward to y = 0 (center of rectangle)
        # So, square's center is at (0, height/2 - square_side/2)
        square_center_y = (height / 2) - (square_side / 2)
        cut_sk = cq.Sketch().rect(square_side, square_side).moved(cq.Location(cq.Vector(0, square_center_y)))
    
        # Subtract square from rectangle
        final_sk = rect_sk.face(cut_sk, mode="s")
    
        # Extrude to 10mm thick
        result = cq.Workplane("XY").placeSketch(final_sk).extrude(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681999/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681999/gpt_generated.step')
