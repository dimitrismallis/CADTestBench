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
        # Create hollow cylinder
        # Outer diameter = 0.85714, so radius = 0.42857
        # Inner diameter = 0.535714, so radius = 0.267857
        # Height = 0.75
        hollow_cylinder = (
            cq.Workplane("XY")
            .cylinder(0.75, 0.42857)  # Create outer cylinder
            .faces(">Z").workplane()  # Select top face
            .hole(0.535714)  # Cut inner hole
        )
        return hollow_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00004495/gpt_generated.stl')
