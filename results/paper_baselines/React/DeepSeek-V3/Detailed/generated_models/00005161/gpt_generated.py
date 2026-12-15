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
        # Create first cylinder
        first_cylinder = cq.Workplane("XY").cylinder(
            height=0.256849,
            radius=0.38527/2
        )
    
        # Create second cylinder connected to the base of the first one
        final_result = (
            first_cylinder
            .faces("<Z")  # Select the bottom face of first cylinder
            .workplane()  # Create new workplane on this face
            .cylinder(
                height=0.493151,
                radius=0.256849/2
            )
        )
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00005161/gpt_generated.stl')
