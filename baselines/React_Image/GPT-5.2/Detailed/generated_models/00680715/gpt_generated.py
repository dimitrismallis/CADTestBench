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
        height = 0.00656
        outer_d = 1.5
        wall_offset = 0.203459  # subtracted twice from OD to get ID
    
        inner_d = outer_d - 2.0 * wall_offset
        if inner_d <= 0:
            raise ValueError(f"Computed inner diameter is non-positive: {inner_d}")
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # Create annular profile and extrude along +Z, then center it about Z=0
        ring = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(height)
            .translate((0, 0, -height / 2.0))
        )
    
        # Rotate so cylinder axis (was Z) becomes X
        ring_x = ring.rotate((0, 0, 0), (0, 1, 0), 90)
    
        return ring_x
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00680715/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00680715/gpt_generated.step')
