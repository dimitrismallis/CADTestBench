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
        rect_len = 120.0   # long dimension (X)
        rect_w   = 30.0    # short edge (Y) -> trapezium base length
        trap_h   = 25.0    # trapezium extension from rectangle (X direction)
        trap_top = 16.0    # trapezium top length (parallel to base), centered for isosceles
        thickness = 12.0   # extrusion distance (Z)
    
        y0 = -rect_w / 2
        y1 =  rect_w / 2
    
        x_base = rect_len
        x_top  = rect_len + trap_h
        top_y0 = -trap_top / 2
        top_y1 =  trap_top / 2
    
        # Build ONE closed outline going around the outside:
        # Rectangle left side -> bottom -> trapezium -> rectangle top -> back to start
        outline = (
            cq.Workplane("XY")
            .moveTo(0, y0)                 # rectangle bottom-left
            .lineTo(x_base, y0)            # along rectangle bottom to attachment corner
            .lineTo(x_top, top_y0)         # trapezium lower slant to far end
            .lineTo(x_top, top_y1)         # trapezium top edge
            .lineTo(x_base, y1)            # trapezium upper slant back to rectangle top-right
            .lineTo(0, y1)                 # along rectangle top to left
            .close()                       # close along rectangle left edge
        )
    
        result = outline.extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670457/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670457/gpt_generated.step')
