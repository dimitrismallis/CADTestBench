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
        outer_size = 1.5
        outer_fillet = 0.157235
        height = 0.655147
    
        inner_size = 1.44759
        inner_fillet = 0.13103
    
        # --- Outer rounded-square sketch (2D) ---
        outer_sk = (
            cq.Sketch()
            .rect(outer_size, outer_size)
            .vertices()
            .fillet(outer_fillet)
        )
    
        outer = cq.Workplane("XY").placeSketch(outer_sk).extrude(height)
    
        # --- Inner rounded-square sketch (2D) for cavity ---
        inner_sk = (
            cq.Sketch()
            .rect(inner_size, inner_size)
            .vertices()
            .fillet(inner_fillet)
        )
    
        mold = (
            outer
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .placeSketch(inner_sk)
            .cutBlind(-height)
        )
    
        # Translate vertically by half the height (so it spans Z=[0, height])
        mold = mold.translate((0, 0, height / 2.0))
    
        return mold
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997753/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997753/gpt_generated.step')
