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
        # Parameters (mm)
        outer_w = 40.0     # outer width (X)
        outer_h = 20.0     # outer height (Y)
        length  = 200.0    # pipe length (Z)
        wall    = 2.5      # wall thickness
    
        # Derived inner dimensions
        inner_w = outer_w - 2 * wall
        inner_h = outer_h - 2 * wall
        if inner_w <= 0 or inner_h <= 0:
            raise ValueError("Wall thickness too large for given outer dimensions.")
    
        # Build: outer solid then cut inner void
        pipe = (
            cq.Workplane("XY")
            .rect(outer_w, outer_h)
            .extrude(length)
            .faces(">Z")
            .workplane()
            .rect(inner_w, inner_h)
            .cutBlind(-length)  # cut back through entire length
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670259/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670259/gpt_generated.step')
