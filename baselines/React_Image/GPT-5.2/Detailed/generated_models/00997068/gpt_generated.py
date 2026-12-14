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
        # Parameters (units as provided)
        L = 0.00875     # X length
        W = 0.74801     # Y width
        H = 0.03125     # Z height
    
        cut_w = 0.1625  # cutout size in X
        cut_h = 0.0125  # cutout size in Y
        cut_from_left = 0.01875  # distance from left edge (min X) to cutout's left edge
    
        # Base solid (centered at origin)
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # Compute cutout center location relative to base center
        x_min = -L / 2.0
        y_min = -W / 2.0
    
        cut_center_x = x_min + cut_from_left + cut_w / 2.0
        # "towards the bottom" -> near min Y edge; place cutout flush to bottom edge
        cut_center_y = y_min + cut_h / 2.0
    
        result = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cut_center_x, cut_center_y)
            .rect(cut_w, cut_h)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997068/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997068/gpt_generated.step')
