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
        # --- Parameters (units as given) ---
        base_len = 0.3
        top_len = 0.225
        trap_h = 0.1875
        extrude_len = 0.75
    
        # Half-dimensions for centering
        b2 = base_len / 2.0
        t2 = top_len / 2.0
        h2 = trap_h / 2.0
    
        # Trapezium points (counter-clockwise), centered at origin
        # Bottom base at y = -h/2, top base at y = +h/2
        pts = [
            (-b2, -h2),
            ( b2, -h2),
            ( t2,  h2),
            (-t2,  h2),
        ]
    
        # Build and extrude the prism
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_len)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998283/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998283/gpt_generated.step')
