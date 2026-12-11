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
        # Parameters
        width = 0.333333
        height = 0.083333
        length = 0.666667  # 0.75 - height
        thickness = 0.083333  # Let's use the same as height for bracket thickness
    
        # Draw the "L" profile as a closed polyline
        # Start at (0,0), go up, right, down, right, down, left, up, left, close
        points = [
            (0, 0),
            (0, length),
            (thickness, length),
            (thickness, thickness),
            (width, thickness),
            (width, 0),
            (0, 0)
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996329/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996329/gpt_generated.step')
