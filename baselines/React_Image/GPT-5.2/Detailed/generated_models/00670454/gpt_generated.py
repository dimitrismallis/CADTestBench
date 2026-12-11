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
        length = 1.125
        width = 1.5
        height = 0.039474
    
        hole_d = 0.059211
        inset_len = 0.108553  # inset from left/right edge along length (X)
        inset_wid = 0.098684  # inset from top/bottom edge along width (Y)
    
        # Base solid (centered)
        base = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # Hole locations in top face workplane coordinates (origin at center)
        x_left = -length / 2 + inset_len
        y_top =  width / 2 - inset_wid
        y_bottom = -width / 2 + inset_wid
    
        result = (
            base
            .faces(">Z").workplane()
            .pushPoints([(x_left, y_top), (x_left, y_bottom)])
            .hole(hole_d)  # through-hole by default when depth=None
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670454/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00670454/gpt_generated.step')
