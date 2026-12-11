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
            .circle(1.5 / 2)  # Convert diameter to radius
            .extrude(0.113636)  # Extrude to specified height
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .hole(0.738636)  # Create through hole with specified diameter
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670817/gpt_generated.stl')
