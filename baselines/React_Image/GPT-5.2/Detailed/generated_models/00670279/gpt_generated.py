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
        height = 0.26068
        outer_d = 1.5
        side_reduction = 0.013033  # reduced from both sides of diameter
    
        outer_r = outer_d / 2.0
        inner_d = outer_d - 2.0 * side_reduction
        inner_r = inner_d / 2.0
    
        ring = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(height)
        )
    
        # Reorient so extrusion/height axis is along Y (i.e., "extrude it along the y-axis")
        ring_y = ring.rotate((0, 0, 0), (1, 0, 0), 90)
    
        return ring_y
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670279/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670279/gpt_generated.step')
