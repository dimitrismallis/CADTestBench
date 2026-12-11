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
        rect_w = 0.75
        rect_h = 0.5
        cut_s  = 0.25
        depth  = 0.25
    
        # Rectangle is centered at origin by default:
        # top edge is at y = +rect_h/2
        # Place square cutout so its top edge aligns with rectangle top edge:
        # square center y = rect_h/2 - cut_s/2
        cut_center_y = rect_h / 2 - cut_s / 2
    
        result = (
            cq.Workplane("XY")
            .rect(rect_w, rect_h)
            .extrude(depth)
            .faces(">Z").workplane()
            .center(0, cut_center_y)
            .rect(cut_s, cut_s)
            .cutBlind(-depth)  # cut through the full depth
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681999/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681999/gpt_generated.step')
