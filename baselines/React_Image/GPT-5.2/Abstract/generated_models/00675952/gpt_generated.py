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
        bottom_width = 60.0   # wider base
        top_width = 30.0      # narrower top
        height_2d = 25.0      # trapezoid height in sketch (Y direction)
        prism_length = 40.0   # extrusion distance in Z
    
        # Half-widths for convenience (sketch centered about X=0)
        b = bottom_width / 2.0
        t = top_width / 2.0
        h = height_2d
    
        # Trapezoid points (counter-clockwise), centered around origin
        pts = [(-b, -h/2), (b, -h/2), (t, h/2), (-t, h/2)]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(prism_length)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00675952/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00675952/gpt_generated.step')
