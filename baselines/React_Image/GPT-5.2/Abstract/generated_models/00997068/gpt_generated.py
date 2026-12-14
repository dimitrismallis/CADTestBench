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
        L = 200.0   # length of the very long rectangle (X)
        W = 40.0    # width (Y)
        T = 6.0     # slight extrusion thickness (Z)
    
        cut_L = L * 0.25      # about 1/4 the length of the original
        cut_W = W * 0.35      # small cutout width
        margin_x = 6.0        # inset from right edge
        margin_y = 4.0        # inset from bottom edge
    
        # Base plate
        base = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # Cutout placed toward the bottom-right of the plate (on top face)
        # Bottom-right in XY means +X and -Y direction.
        cutout = (
            base.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(L/2 - cut_L/2 - margin_x, -W/2 + cut_W/2 + margin_y)
            .rect(cut_L, cut_W)
            .cutBlind(-T)  # cut down through the full thickness
        )
    
        return cutout
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997068/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997068/gpt_generated.step')
