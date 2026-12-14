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
        # Convert dimensions from meters to millimeters
        length_mm = 0.61135 * 1000
        width_mm = 0.36026 * 1000
        height_mm = 0.33843 * 1000
    
        # Create a centered rectangular prism
        box = cq.Workplane("XY").box(length_mm, width_mm, height_mm, centered=True)
    
        return box
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00031181/gpt_generated.stl')
