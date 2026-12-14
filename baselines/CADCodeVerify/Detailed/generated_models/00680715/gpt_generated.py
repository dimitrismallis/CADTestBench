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
        height = 0.00656
        outer_d = 1.5
        wall = 0.203459
        inner_d = outer_d - 2 * wall
        outer_r = outer_d / 2
        inner_r = inner_d / 2
    
        # Draw ring profile on YZ plane, centered at (0,0,0)
        ring = (
            cq.Workplane("YZ")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(height, both=False)
        )
    
        # Move so that the center of the ring is at x = height/2
        ring = ring.translate((height/2, 0, 0))
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00680715/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00680715/gpt_generated.step')
