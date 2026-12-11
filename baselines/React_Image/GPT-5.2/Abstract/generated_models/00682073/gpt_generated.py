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
        base_L = 90.0   # larger side (X direction)
        base_W = 45.0   # smaller side (Y direction)
        base_H = 25.0   # height (Z direction)
    
        # Cutout rectangle: longer side is ~2/3 of base longer side
        cut_L = (2.0 / 3.0) * base_L
        cut_W = 20.0                 # choose a reasonable thickness for the "U" legs
        cut_depth = base_H - 3.0     # leave a small floor so it is a negative blind extrude
    
        # Ensure cutout fits inside base width
        cut_W = min(cut_W, base_W - 6.0)
    
        # Position so it is centered in X, and touches the top edge in +Y.
        # Base spans Y = [-base_W/2, +base_W/2]
        # Cutout spans Y = [y0 - cut_W/2, y0 + cut_W/2]
        # Want top of cutout at +base_W/2 => y0 = +base_W/2 - cut_W/2
        y0 = (base_W / 2.0) - (cut_W / 2.0)
    
        # --- Model ---
        base = cq.Workplane("XY").rect(base_L, base_W).extrude(base_H)
    
        u_shape = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, y0)
            .rect(cut_L, cut_W)
            .cutBlind(-cut_depth)  # negative extrude (downwards from top face)
        )
    
        return u_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00682073/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00682073/gpt_generated.step')
