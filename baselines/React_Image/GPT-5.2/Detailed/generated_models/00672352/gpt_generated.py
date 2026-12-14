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
        # Dimensions (units as provided)
        L = 0.75
        W = 0.375
        H = 0.015611
    
        hole_d = 0.09375
        pad = 0.015625
    
        # With a centered box, edges are at +/-L/2 and +/-W/2.
        # Hole center is inset by pad from the +X (right) and +Y (top) edges.
        hx = (L / 2.0) - pad
        hy = (W / 2.0) - pad
    
        result = (
            cq.Workplane("XY")
            .box(L, W, H, centered=True)
            .faces(">Z")
            .workplane()
            .pushPoints([(hx, hy)])
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672352/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00672352/gpt_generated.step')
