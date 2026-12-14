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
        # Create the rectangular box: length=0.9, width=1.5, height=0.75
        # Then add a circular hole with diameter=0.45, offset 0.075 units to the left from center
    
        result = (
            cq.Workplane("XY")
            .rect(0.9, 1.5)
            .extrude(0.75)
            .faces(">Z")
            .workplane()
            .center(-0.075, 0)  # offset 0.075 units towards the left
            .hole(0.45)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670231/gpt_generated.stl')
