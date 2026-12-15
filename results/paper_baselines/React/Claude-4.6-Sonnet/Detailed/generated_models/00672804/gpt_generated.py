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
        # Create a square base: 1.5 x 1.5 x 0.1125
        result = (
            cq.Workplane("XY")
            .rect(1.5, 1.5)
            .extrude(0.1125)
            .faces(">Z")
            .workplane()
            .hole(0.15)  # diameter = 0.15, through all
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00672804/gpt_generated.stl')
