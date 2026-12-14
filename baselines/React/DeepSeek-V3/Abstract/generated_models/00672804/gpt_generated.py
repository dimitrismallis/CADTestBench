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
        # Create a square plate with a centered hole
        result = (
            cq.Workplane("XY")               # Start on XY plane
            .rect(20, 20)                    # Draw a 20mm square
            .extrude(2)                      # Extrude 2mm to make a plate
            .faces(">Z")                     # Select top face
            .workplane()                     # Create workplane on top face
            .hole(2)                         # Add 2mm diameter centered hole
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00672804/gpt_generated.stl')
