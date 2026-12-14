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
        # Create horizontal hollow cylinder directly on YZ plane (X-axis direction)
        cylinder = (
            cq.Workplane("YZ")
            .cylinder(height=1.5, radius=0.375)
            .faces(">X")
            .workplane()
            .hole(0.3125)
        )
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00004596/gpt_generated.stl')
