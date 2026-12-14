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
        # Dimensions from prompt
        width = 0.333333
        height = 0.083333
        length = 0.666667  # 0.75 - height
    
        t = height  # leg thickness
    
        cut_len = length - t
        cut_wid = width - t
        if cut_len <= 0 or cut_wid <= 0:
            return cq.Workplane("XY").box(length, width, height)
    
        # Outer solid: a thin plate
        part = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Cutout positioned in +X +Y corner to leave an L (two legs thickness t)
        cut_center_x = (length - t) / 2.0
        cut_center_y = (width - t) / 2.0
    
        part = (
            part
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cut_center_x, cut_center_y)
            .rect(cut_len, cut_wid)
            .cutThruAll()
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996329/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996329/gpt_generated.step')
