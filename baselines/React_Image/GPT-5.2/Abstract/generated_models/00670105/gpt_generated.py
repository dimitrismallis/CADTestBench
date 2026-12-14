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
        width = 60.0          # overall width of the pentagon base (rectangle width)
        rect_h = 30.0         # height of the rectangular lower portion
        roof_h = 20.0         # height of the triangular upper portion
        prism_h = 40.0        # extrusion height
    
        # Coordinates of a "house" pentagon (lower part rectangular):
        # ( -w/2, 0 ) -> ( w/2, 0 ) -> ( w/2, rect_h ) -> ( 0, rect_h + roof_h ) -> ( -w/2, rect_h )
        w = width
        pts = [
            (-w/2, 0.0),
            ( w/2, 0.0),
            ( w/2, rect_h),
            ( 0.0, rect_h + roof_h),
            (-w/2, rect_h),
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(prism_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670105/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00670105/gpt_generated.step')
