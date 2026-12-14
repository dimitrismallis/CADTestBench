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
        # ---- Parameters (mm) ----
        bottom_width = 60.0   # longer base of trapezium
        top_width    = 30.0   # shorter base of trapezium (centered)
        height       = 20.0   # trapezium height (in Y)
        length       = 200.0  # extrusion length (in Z) - "large amount"
    
        # Half widths for symmetric construction about Y axis
        bw = bottom_width / 2.0
        tw = top_width / 2.0
    
        # Trapezium vertices (counter-clockwise), centered in X:
        # bottom at y=0, top at y=height
        pts = [(-bw, 0), (bw, 0), (tw, height), (-tw, height)]
    
        # Build profile and extrude
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(length)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998283/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998283/gpt_generated.step')
