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
        # Define dimensions
        size = 0.86802
        height = 0.152284
    
        # Create the combined profile using Sketch API
        profile = (
            cq.Sketch()
            .rect(size, size)  # Create the square
            .reset()  # Clear selection
            .segment((size/2, size/2), (size/2, -size/2))  # Right side
            .segment((size/2, -size/2), (-size/2, -size/2))  # Bottom
            .segment((-size/2, -size/2), (-size/2, size/2))  # Left side
            .arc((-size/2, size/2), (0, size/2 + size/2), (size/2, size/2))  # Semicircle top
            .assemble()  # Combine all segments into a single face
        )
    
        # Extrude the profile to create the 3D object
        result = cq.Workplane("XY").placeSketch(profile).extrude(height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00984488/gpt_generated.stl')
