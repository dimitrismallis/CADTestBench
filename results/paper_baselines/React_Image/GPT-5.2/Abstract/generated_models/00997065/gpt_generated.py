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
        square_size = 40.0          # side length of main square
        tab_w = 6.0                 # width of each side rectangle (in X direction)
        tab_h = 2.0 * tab_w         # height of each rectangle (in Y direction), per prompt
        depth = 5.0                 # extrusion depth ("small depth")
    
        half = square_size / 2.0
    
        # Build the top profile as a single closed outline:
        # Central square spans x,y in [-half, +half].
        # Left tab spans x in [-(half+tab_w), -half], y in [-tab_h/2, +tab_h/2].
        # Right tab spans x in [+half, +(half+tab_w)], y in [-tab_h/2, +tab_h/2].
        pts = [
            (-half - tab_w, -tab_h / 2.0),  # start at outer-left bottom of left tab
            (-half,         -tab_h / 2.0),  # to inner-left bottom of left tab
            (-half,         -half),         # down to bottom-left of square
            ( half,         -half),         # to bottom-right of square
            ( half,         -tab_h / 2.0),  # up to inner-right bottom of right tab
            ( half + tab_w, -tab_h / 2.0),  # to outer-right bottom of right tab
            ( half + tab_w,  tab_h / 2.0),  # up to outer-right top of right tab
            ( half,          tab_h / 2.0),  # to inner-right top of right tab
            ( half,          half),         # up to top-right of square
            (-half,          half),         # to top-left of square
            (-half,          tab_h / 2.0),  # down to inner-left top of left tab
            (-half - tab_w,  tab_h / 2.0),  # to outer-left top of left tab
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997065/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997065/gpt_generated.step')
