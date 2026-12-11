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
        # Define the scale factor
        scale_factor = 9.711714302145034
    
        # Define the star points and scale them
        original_points = [
            (0, 0.07722659),
            (0.01489577, 0.03904715),
            (0.07129721, 0.03904715),
            (0.01778815, 0.01070181),
            (0.05105054, -0.0378901),
            (0, -0.0083879),
            (-0.0539429, -0.03470857),
            (-0.02183747, 0.006074),
            (-0.07071871, 0.02429601),
            (-0.01865585, 0.036444)
        ]
    
        # Scale all points
        scaled_points = [(x * scale_factor, y * scale_factor) for x, y in original_points]
    
        # Define the extrusion height and scale it
        height = 0.0634998086654784 * scale_factor
    
        # Create the star using the fluent API with scaled points
        star_3d = (cq.Workplane("XY")
                   .polyline(scaled_points)
                   .close()  # Close the polyline to complete the star
                   .extrude(height))
    
        return star_3d
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00681589/gpt_generated.stl')
