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
        # Create the main rectangular prism
        prism = (
            cq.Workplane("XY")
            .box(1, 0.1, 1.25)  # length, width, height
        )
    
        # Create the rectangular hole positioned from bottom face
        prism_with_hole = (
            prism.faces("<Z").workplane(offset=0.25 + 0.075/2)  # 0.25 padding + half hole height
            .rect(0.5, 0.1)  # Hole dimensions (width matches prism)
            .cutBlind(0.075)  # Cut depth matches hole height
        )
    
        return prism_with_hole
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00521025/gpt_generated.stl')
