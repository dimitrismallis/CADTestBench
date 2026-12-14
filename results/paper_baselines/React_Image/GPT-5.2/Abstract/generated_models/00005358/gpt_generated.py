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
        outer_d = 24.0
        inner_d = 18.0
        height  = 6.0
        edge_fillet = 0.6
    
        # --- Model: ring (washer) ---
        ring = (
            cq.Workplane("XY")
            .circle(outer_d / 2)
            .circle(inner_d / 2)
            .extrude(height)
        )
    
        # Fillet circular edges on top and bottom faces
        ring = ring.faces(">Z").edges("%CIRCLE").fillet(edge_fillet)
        ring = ring.faces("<Z").edges("%CIRCLE").fillet(edge_fillet)
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00005358/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00005358/gpt_generated.step')
