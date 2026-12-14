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
        # Define the star points in order
        star_points = [
            (0, 0.07722659),
            (0.01489577, 0.03904715),
            (0.07129721, 0.03904715),
            (0.01778815, 0.01070181),
            (0.05105054, -0.0378901),
            (0, -0.0083879),
            (-0.0539429, -0.03470857),
            (-0.02183747, 0.006074),
            (-0.07071871, 0.02429601),
            (-0.01865585, 0.036444),
            (0.0, 0.0772265)  # Closing point
        ]
    
        # Create the star shape and extrude it
        star = (
            cq.Workplane("XY")
            .polyline(star_points)
            .close()
            .extrude(0.0634998086654784)
            .val()  # Get the solid for scaling
        )
    
        # Scale the solid
        scaled_star = star.scale(9.711714302145034)
    
        # Return as a Workplane object
        return cq.Workplane("XY").newObject([scaled_star])
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00681589/gpt_generated.stl')
