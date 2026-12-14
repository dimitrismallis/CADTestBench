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
        width = 80.0       # overall X size
        height = 50.0      # overall Y size
        cut_w = 12.0       # corner cutout width (X)
        cut_h = 10.0       # corner cutout height (Y)
        thickness = 5.0    # extrusion height (Z)
    
        # Centers of the cutout rectangles (bottom-left and bottom-right)
        bl_center = (-width/2 + cut_w/2, -height/2 + cut_h/2)
        br_center = ( width/2 - cut_w/2, -height/2 + cut_h/2)
    
        sk = (
            cq.Sketch()
            .rect(width, height)  # base
            .push([bl_center, br_center])
            .rect(cut_w, cut_h, mode="s")  # subtract cutouts
        )
    
        result = cq.Workplane("XY").placeSketch(sk).extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00984234/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00984234/gpt_generated.step')
