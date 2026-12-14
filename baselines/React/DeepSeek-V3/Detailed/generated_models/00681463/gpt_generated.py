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
        # Create the base rectangular object
        width = 0.004152
        result = (
            cq.Workplane("XY")
            .box(1.5, width, 0.720946, centered=True)
            # Fillet the edges along the length (Y-axis edges)
            # Using half the width as the fillet radius
            .edges("|Y")
            .fillet(width/2)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00681463/gpt_generated.stl')
