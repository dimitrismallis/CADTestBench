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
        # Dimensions in meters converted to millimeters
        length = 0.61135 * 1000  # 611.35 mm
        width = 0.36026 * 1000   # 360.26 mm
        height = 0.33843 * 1000  # 338.43 mm
    
        # Create a box centered at the origin
        result = cq.Workplane("XY").box(length, width, height, centered=True)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00031181/gpt_generated.stl')
