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
        # Create the main rectangle and extrude it in positive Z direction
        main_body = cq.Workplane("XY").rect(1.05, 0.375).extrude(0.9)
    
        # Create left protrusion and extrude in negative Z direction
        # Position so that the rectangle is centered in Y but offset in X to attach to the left side
        left_protrusion = cq.Workplane("XY").center(-(1.05/2 + 0.6/2), 0).rect(0.6, 0.15).extrude(-0.9)
    
        # Create right protrusion and extrude in negative Z direction
        # Position so that the rectangle is centered in Y but offset in X to attach to the right side
        right_protrusion = cq.Workplane("XY").center((1.05/2 + 0.6/2), 0).rect(0.6, 0.15).extrude(-0.9)
    
        # Union all parts together
        result = main_body.union(left_protrusion).union(right_protrusion)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520130/gpt_generated.stl')
