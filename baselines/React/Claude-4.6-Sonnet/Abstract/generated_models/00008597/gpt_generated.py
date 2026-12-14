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
        # Create a square (20mm x 20mm) on the XY plane and extrude it 10mm
        result = (
            cq.Workplane("XY")
            .rect(20, 20)
            .extrude(10)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00008597/gpt_generated.stl')
