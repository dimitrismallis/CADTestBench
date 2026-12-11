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
        rect_h = 40.0
        rect_w = 2.0 * rect_h          # width is twice height
        base_thk = 4.0
    
        wall_thk = 3.0
        wall_h = 30.0
        inner_corner_r = 1.2
    
        inner_w = rect_w - 2.0 * wall_thk
        inner_h = rect_h - 2.0 * wall_thk
        if inner_w <= 0 or inner_h <= 0:
            raise ValueError("wall_thk too large for given base size")
    
        # Keep fillet radius valid
        r = min(inner_corner_r, 0.49 * min(inner_w, inner_h))
    
        # --- Base ---
        part = cq.Workplane("XY").rect(rect_w, rect_h).extrude(base_thk)
    
        # --- Wall sketch as a ring: outer rect minus inner rect with filleted corners ---
        wall_sk = (
            cq.Sketch()
            .rect(rect_w, rect_h)                       # outer boundary (add)
            .rect(inner_w, inner_h, mode="s")           # inner cutout (subtract)
            .vertices()                                 # (these are the inner rect's vertices after subtraction)
            .fillet(r)                                  # fillet inside corners in 2D
        )
    
        # --- Extrude walls from top of base ---
        part = (
            part.faces(">Z").workplane(centerOption="CenterOfMass")
            .placeSketch(wall_sk)
            .extrude(wall_h)
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998749/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998749/gpt_generated.step')
