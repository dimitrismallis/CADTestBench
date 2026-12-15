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
        # --- Parameters (units as provided) ---
        L = 0.448905   # overall length (X)
        W = 0.75       # overall width  (Y)
        D = 0.136861   # extrusion depth (Z)
    
        hole_L = 0.328467  # hole length (X)
        hole_W = 0.229927  # hole width  (Y)
        gap = 0.104015     # space between holes (between facing X edges)
    
        # Rounded corner radius (<= min/2)
        hole_r = 0.25 * min(hole_L, hole_W)
    
        # Hole centers symmetric about the vertical centerline (Y axis)
        center_dx = (hole_L / 2.0) + (gap / 2.0)
    
        # --- Base block ---
        block = cq.Workplane("XY").rect(L, W).extrude(D)
    
        # --- Hole sketch: two rounded rectangles ---
        hole_sk = (
            cq.Sketch()
            .push([( -center_dx, 0.0), ( center_dx, 0.0)])
            .rect(hole_L, hole_W)
            .reset()
            .vertices()
            .fillet(hole_r)
        )
    
        # Cut holes through
        result = (
            block
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .placeSketch(hole_sk)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997878/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997878/gpt_generated.step')
