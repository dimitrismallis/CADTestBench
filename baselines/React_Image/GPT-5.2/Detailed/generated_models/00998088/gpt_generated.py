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
        L = 1.5
        W = 0.413793
        H = 0.031034
    
        cut_L = (L - 1.28276) / 2.0
        cut_W = W - 0.31034
        fillet_r = 0.025
    
        # Pocket placement:
        # Align each cutout with the corresponding outer edge in X,
        # and centered in Y so it's aligned with the long-edges of the plate.
        x_offset = (L / 2.0) - (cut_L / 2.0)
    
        # --- Base plate ---
        base = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Cutout sketch (with two rounded corners on the "outer" side) ---
        # We build the profile centered at origin. We fillet the two vertices at max X
        # (these correspond to the two corners on the outer long-edge side when placed).
        pocket_profile = (
            cq.Sketch()
            .rect(cut_L, cut_W)
            .vertices(">X")
            .fillet(fillet_r)
        )
    
        # --- Apply two symmetric cutouts ---
        result = (
            base.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints([(-x_offset, 0), (x_offset, 0)])
            .placeSketch(pocket_profile)
            .cutBlind(-H)  # cut down through the thickness
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998088/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998088/gpt_generated.step')
