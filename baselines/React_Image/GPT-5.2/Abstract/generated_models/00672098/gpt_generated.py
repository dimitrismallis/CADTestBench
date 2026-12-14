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
        outer_w = 60.0     # overall width (X)
        outer_h = 50.0     # overall height (Y)
        wall = 8.0         # wall thickness of the U
        opening_depth = 32.0  # how far the opening goes down from the top
        thickness = 6.0    # extrusion thickness (Z)
    
        # Derived inner cutout size (creates the hollow + opening)
        inner_w = outer_w - 2 * wall
        inner_h = opening_depth
    
        # U-profile: outer rectangle minus an inner rectangle positioned near the top,
        # leaving bottom and side walls -> U shape open at the top.
        u_profile = (
            cq.Workplane("XY")
            .rect(outer_w, outer_h)
            .rect(inner_w, inner_h)
            .extrude(thickness)
        )
    
        # Move the inner rectangle cutout up so the opening is at the top edge
        # (CadQuery stacks both rectangles at the same center by default; so we cut
        # using a separate operation located near the top).
        cutout = (
            cq.Workplane("XY")
            .center(0, (outer_h/2) - (inner_h/2))  # shift cutout upward
            .rect(inner_w, inner_h)
            .extrude(thickness + 1)  # a bit extra to ensure full cut
        )
    
        result = u_profile.cut(cutout)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672098/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00672098/gpt_generated.step')
