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
        base_len = 1.49593
        top_len  = 0.910569
        trap_h   = 0.382114
        x_shift  = 0.026423
        width    = 0.589754  # extrusion distance
    
        # Centered trapezoid (before shifting)
        yb = -trap_h / 2.0
        yt =  trap_h / 2.0
        xb = base_len / 2.0
        xt = top_len  / 2.0
    
        pts = [
            (-xb, yb),
            ( xb, yb),
            ( xt, yt),
            (-xt, yt),
        ]
    
        # Create profile, shift in +X, extrude, then recenter extrusion about Z=0
        result = (
            cq.Workplane("XY")
            .polyline(pts).close()
            .translate((x_shift, 0, 0))
            .extrude(width)
            .translate((0, 0, -width / 2.0))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00675952/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00675952/gpt_generated.step')
