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
        # Parameters (units as provided)
        height = 1.5
        od = 0.75
        id_ = 0.3125
    
        ro = od / 2.0
        ri = id_ / 2.0
    
        # Build as vertical tube first (axis along +Z), then rotate horizontal
        tube = (
            cq.Workplane("XY")
            .circle(ro)
            .circle(ri)
            .extrude(height)
        )
    
        # Rotate so axis goes from Z to X (horizontal)
        tube = tube.rotate((0, 0, 0), (0, 1, 0), 90)
    
        return tube
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00004596/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00004596/gpt_generated.step')
