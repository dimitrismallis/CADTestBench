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
        length = 1.5
        width = 1.2
        height = 0.15
        large_hole_d = 0.675
        small_hole_d = 0.1968
        edge_offset = 0.033
    
        # Calculate X positions for small holes
        x_left = -length/2 + edge_offset
        x_right = length/2 - edge_offset
        y_center = 0
    
        # Create base box
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            # Large central hole
            .faces(">Z").workplane()
            .hole(large_hole_d)
            # Two small holes at left and right
            .pushPoints([(x_left, y_center), (x_right, y_center)])
            .hole(small_hole_d)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00034239/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00034239/gpt_generated.step')
