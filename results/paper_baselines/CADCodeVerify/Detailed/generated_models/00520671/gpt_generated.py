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
        # Parameters
        base_d = 1.5
        base_h = 0.06
        center_d = 0.75
        center_h = 0.375
        rect_l = 0.21
        rect_w = 0.45
        rect_pad = 0.12
    
        # Base cylinder
        base = cq.Workplane("XY").cylinder(base_h, base_d / 2)
    
        # Central cylinder
        center = cq.Workplane("XY").cylinder(center_h, center_d / 2)
    
        # Rectangle cutout position:
        # The right edge of the rectangle should be (base_d/2 - rect_pad) from center.
        # So, the rectangle's center X = (base_d/2 - rect_pad) - rect_l/2
        rect_center_x = (base_d / 2) - rect_pad - (rect_l / 2)
        rect_center_y = 0
        # Place rectangle so it fully cuts through the base cylinder
        rect_cut = (
            cq.Workplane("XY")
            .center(rect_center_x, rect_center_y)
            .rect(rect_l, rect_w)
            .extrude(base_h * 2)  # Extrude enough to cut through the base
        )
    
        # Subtract rectangle from base
        result = base.cut(rect_cut)
    
        # Add the central cylinder
        result = result.union(center)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520671/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520671/gpt_generated.step')
