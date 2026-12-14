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
        width = 40      # width of the base rectangle
        height = 30     # height of the rectangle part
        roof_height = 20  # height of the triangle (roof) part
        prism_depth = 15  # extrusion depth
    
        # Define the 5 points of the "house" pentagon, starting from bottom left, CCW
        pts = [
            (-width/2, -height/2),                # bottom left
            (width/2, -height/2),                 # bottom right
            (width/2, height/2),                  # top right of rectangle
            (0, height/2 + roof_height),          # top peak (triangle)
            (-width/2, height/2),                 # top left of rectangle
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(prism_depth)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670105/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670105/gpt_generated.step')
