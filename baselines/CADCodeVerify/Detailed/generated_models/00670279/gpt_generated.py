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
        height = 0.26068
        outer_d = 1.5
        wall = 0.013033
        inner_d = outer_d - 2 * wall
    
        # Create ring profile on YZ plane and extrude along Y
        ring = (
            cq.Workplane("YZ")
            .center(0, 0)
            .circle(outer_d / 2)
            .circle(inner_d / 2)
            .extrude(height, both=False)
        )
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670279/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670279/gpt_generated.step')
