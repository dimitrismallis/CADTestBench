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
        # Create the main cylinder
        cylinder = (
            cq.Workplane("XY")
            .cylinder(height=0.09494, radius=0.75)  # radius = diameter/2 = 1.5/2
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .hole(0.93038)  # Create centered through hole
        )
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00003801/gpt_generated.stl')
