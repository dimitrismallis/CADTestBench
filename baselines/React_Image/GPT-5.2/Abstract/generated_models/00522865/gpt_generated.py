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
        base_L = 80.0
        base_W = 50.0
        base_H = 8.0  # "slightly extrude"
    
        pocket_scale = 0.5
        pocket_depth = base_H * 0.6  # a hollow pocket cut from top, not thru
    
        top_scale = 0.75
        top_H = base_H * 0.25  # 1/4th extrusion of original
    
        tiny_L = 10.0
        tiny_W = 4.0
        tiny_H = 2.0  # "very tiny rectangles and extrude them"
        tiny_x_offset = (base_L * top_scale) * 0.25  # on either side of vertical symmetry
        tiny_y_offset = -(base_W * top_scale) * 0.15 # slightly below horizontal symmetry
    
        # --- Base plate ---
        base = cq.Workplane("XY").rect(base_L, base_W).extrude(base_H)
    
        # --- Center pocket (half size of base) ---
        pocket_L = base_L * pocket_scale
        pocket_W = base_W * pocket_scale
        base = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(pocket_L, pocket_W)
            .cutBlind(-pocket_depth)
        )
    
        # --- Top pad (3/4 size, centered on top) ---
        top_L = base_L * top_scale
        top_W = base_W * top_scale
        base = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(top_L, top_W)
            .extrude(top_H)
        )
    
        # --- Two tiny raised rectangles on top pad ---
        base = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([( tiny_x_offset, tiny_y_offset), (-tiny_x_offset, tiny_y_offset)])
            .rect(tiny_L, tiny_W)
            .extrude(tiny_H)
        )
    
        return base
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00522865/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00522865/gpt_generated.step')
