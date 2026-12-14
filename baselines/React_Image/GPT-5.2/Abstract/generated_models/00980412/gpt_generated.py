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
        # --- Parameters (mm) ---
        base = 80.0          # triangle base length
        height = 180.0       # triangle height (more than twice base)
        wall = 8.0           # rack wall thickness (approximate)
        extrude_h = 20.0     # thickness in Z
    
        # Create an "inner" similar triangle by scaling about the right-angle corner (origin).
        # This yields a consistent-looking hollow rack and is robust for extrusion.
        k = 1.0 - (2.0 * wall / min(base, height))
        k = max(0.1, min(0.95, k))  # clamp to keep inner triangle valid
    
        inner_base = base * k
        inner_height = height * k
    
        outer_pts = [(0, 0), (base, 0), (0, height)]
        inner_pts = [(0, 0), (inner_base, 0), (0, inner_height)]
    
        rack = (
            cq.Workplane("XY")
            .polyline(outer_pts).close()
            .polyline(inner_pts).close()
            .extrude(extrude_h)
        )
    
        return rack
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00980412/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00980412/gpt_generated.step')
