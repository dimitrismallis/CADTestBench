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
        # Create the base cylinder
        result = (
            cq.Workplane("XY")
            .circle(0.95/2)  # Convert diameter to radius
            .extrude(0.475)  # Extrude to specified height
    
            # Add rectangular feature on top
            .faces(">Z")  # Select top face
            .workplane()  # Create new workplane on top face
            .rect(0.76, 0.7)  # Create centered rectangle
            .extrude(0.0275 + 0.2375)  # Combine both extrusions in one operation
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00672355/gpt_generated.stl')
