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
        # Create base square
        result = (
            cq.Workplane("XY")
            .rect(1.5, 1.5)  # 1.5x1.5 square
            .extrude(0.1125)  # Extrude to height 0.1125
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .hole(0.15)  # Add 0.15 diameter hole
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00672804/gpt_generated.stl')
