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
        # Define dimensions
        length = 1.5
        width = 0.004152
        height = 0.720946
        max_fillet_radius = min(width, height) / 2.0 - 0.0001  # Slightly less than half the minimum dimension
    
        # Create the rectangular box
        result = cq.Workplane("XY").box(length, width, height)
    
        # Select edges along the length (parallel to X-axis) and apply fillet
        # Using the maximum possible fillet radius
        result = result.edges("|X").fillet(max_fillet_radius)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00681463/gpt_generated.stl')
