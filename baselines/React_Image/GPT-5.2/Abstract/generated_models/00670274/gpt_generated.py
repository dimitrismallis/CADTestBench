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
        L = 80.0   # overall length (X)
        W = 50.0   # overall width (Y)
        H = 10.0   # overall height (Z)
    
        cut_sq = 8.0     # square cutout size
        cut_depth = 4.0  # depth of cutout
    
        # Corner cutout centers are inset by half the cutout size from each edge
        x_off = L / 2 - cut_sq / 2
        y_off = W / 2 - cut_sq / 2
    
        # --- Base solid from a rectangle sketch ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Four corner square cutouts (pockets) from the top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([
                ( x_off,  y_off),
                (-x_off,  y_off),
                (-x_off, -y_off),
                ( x_off, -y_off),
            ])
            .rect(cut_sq, cut_sq)
            .cutBlind(-cut_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670274/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670274/gpt_generated.step')
