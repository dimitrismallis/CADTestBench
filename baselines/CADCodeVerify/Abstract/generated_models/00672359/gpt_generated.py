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
        square_side = 20
        thickness = 4
    
        # Define the points for the combined shape:
        # Start at bottom-left of square, go CCW:
        # Square: (0,0) → (square_side,0) → (square_side,square_side) → (0,square_side)
        # Triangle attached to top: (0,square_side) → (square_side,square_side) → (square_side, square_side + square_side) → (0,square_side)
        pts = [
            (0, 0),  # bottom-left
            (square_side, 0),  # bottom-right
            (square_side, square_side),  # top-right of square (also right-angle of triangle)
            (square_side, square_side + square_side),  # triangle top
            (0, square_side),  # top-left of square (also triangle left)
        ]
    
        # Create the wire
        profile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
        )
    
        # Extrude the profile
        result = profile.extrude(thickness)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672359/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672359/gpt_generated.step')
