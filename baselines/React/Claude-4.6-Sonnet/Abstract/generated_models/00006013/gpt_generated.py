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
        # Create a large rectangle and marginally extrude it
        # Large rectangle: 200mm x 150mm, extruded by 2mm (marginal extrusion)
        result = (
            cq.Workplane("XY")
            .rect(200, 150)       # Large rectangle
            .extrude(2)           # Marginal (small) extrusion
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00006013/gpt_generated.stl')
