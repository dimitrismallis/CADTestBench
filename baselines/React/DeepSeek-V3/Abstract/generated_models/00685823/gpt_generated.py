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
        # Create a square with circular cutout in top-right corner
        square_size = 20  # Size of the square
        thickness = 10    # Extrusion thickness
    
        result = (
            cq.Workplane("XY")
            # First create the solid square
            .rect(square_size, square_size)
            .extrude(thickness)
            # Select top face and create workplane
            .faces(">Z").workplane()
            # Create construction rectangle to locate corner point
            .rect(square_size, square_size, forConstruction=True)
            # Select the top-right vertex
            .vertices(">X and >Y")
            # Create circle centered at this vertex
            .circle(square_size/2)
            # Cut the circle through the entire thickness
            .cutThruAll()
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, '/home/make/GIT_CODE/cad-experiments-runner/experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00685823/gpt_generated.stl')
