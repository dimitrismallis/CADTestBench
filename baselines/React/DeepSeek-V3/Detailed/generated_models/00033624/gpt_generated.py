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
        # Dimensions
        length = 0.21429
        width = 0.75
        height = 0.21429
        hole_diameter = 0.05371
        padding = 0.048699
    
        # Calculate hole positions (distance from center to hole center)
        hole_offset = (width/2) - padding - (hole_diameter/2)
    
        # Create base rectangle
        result = cq.Workplane("XY").box(length, width, height)
    
        # Add holes along the width (Y-axis)
        result = (result
            .faces(">Z").workplane()  # Select top face
            .rect(0, width - 2*padding, forConstruction=True)  # Construction line for hole centers
            .vertices()  # Select both ends of construction line
            .hole(hole_diameter)  # Create holes
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00033624/gpt_generated.stl')
