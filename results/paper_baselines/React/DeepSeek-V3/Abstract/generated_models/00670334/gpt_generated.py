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
        # Create a rectangle sketch and extrude it
        result = (
            cq.Workplane("XY")
            .rect(50, 30)  # 50mm x 30mm rectangle
            .extrude(10)   # Extrude 10mm in Z direction
            # Add hole at center of top face
            .faces(">Z")   # Select top face
            .workplane()   # Create workplane on top face
            .hole(15)      # Add 15mm diameter hole
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670334/gpt_generated.stl')
