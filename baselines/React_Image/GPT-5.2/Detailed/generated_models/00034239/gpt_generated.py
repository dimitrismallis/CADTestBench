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
        # Parameters (units as given)
        length = 1.5
        width = 1.2
        height = 0.15
    
        big_hole_d = 0.675
        small_hole_d = 0.1968
    
        edge_margin = 0.033  # distance from left/right edges to small hole centers
    
        # Compute X positions for the small holes (from centered box edges at ±length/2)
        x_small = (length / 2.0) - edge_margin
    
        result = (
            cq.Workplane("XY")
            .box(length, width, height, centered=True)
            .faces(">Z").workplane()
            # Cut large center hole
            .hole(big_hole_d)
            # Cut two small holes left/right
            .pushPoints([(-x_small, 0.0), (x_small, 0.0)])
            .hole(small_hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00034239/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00034239/gpt_generated.step')
