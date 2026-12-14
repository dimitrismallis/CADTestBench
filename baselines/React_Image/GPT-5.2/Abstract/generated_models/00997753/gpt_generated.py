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
        outer_size = 100.0        # overall outer square size
        outer_corner_r = 10.0     # outer corner radius
        height = 30.0             # mold height
    
        wall = 5.0                # wall thickness
        inner_corner_r = 7.0      # inner corner radius
    
        inner_size = outer_size - 2.0 * wall
        if inner_size <= 0:
            raise ValueError("wall too large for given outer_size")
    
        # Limit inner corner radius so it stays valid
        inner_corner_r = min(inner_corner_r, inner_size / 2.0 - 0.1)
        outer_corner_r = min(outer_corner_r, outer_size / 2.0 - 0.1)
    
        # --- Outer profile as a Sketch (supports vertex fillet in 2D) ---
        outer_sk = cq.Sketch().rect(outer_size, outer_size).vertices().fillet(outer_corner_r)
    
        solid = cq.Workplane("XY").placeSketch(outer_sk).extrude(height)
    
        # --- Inner cut profile on top face ---
        inner_sk = cq.Sketch().rect(inner_size, inner_size).vertices().fillet(inner_corner_r)
    
        result = (
            solid
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .placeSketch(inner_sk)
            .cutBlind(-height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997753/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997753/gpt_generated.step')
