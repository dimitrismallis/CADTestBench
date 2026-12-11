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
        # Create the base rectangle and extrude it first
        result = (
            cq.Workplane("XY")
            .rect(0.74999, 0.73843)  # Create base rectangle
            .extrude(0.11078)  # Extrude to specified height
            .edges("|Z")  # Select vertical edges
            .fillet(0.038)  # Fillet vertical edges
            .faces(">Z")  # Select top face
            .edges()  # Select all edges of top face
            .fillet(0.038)  # Fillet top edges
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00521969/gpt_generated.stl')
