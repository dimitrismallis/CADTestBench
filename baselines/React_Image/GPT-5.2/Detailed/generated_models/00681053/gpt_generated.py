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
        # --- Parameters (units as given) ---
        page_len = 0.46077   # X direction (away from spine)
        page_wid = 0.75      # Y direction (along spine)
        page_thk = 0.048077  # Z thickness
    
        # Opening angle between covers/pages (obtuse > 90)
        open_angle_deg = 130.0
        half_angle = open_angle_deg / 2.0
    
        # --- Build one page as a box whose spine edge lies on the Y axis at X=0 ---
        # Make box with lower-left corner at origin in X, centered in Y, centered in Z.
        # This gives the spine edge at x=0, z from -thk/2..+thk/2, y from -wid/2..+wid/2.
        page = cq.Workplane("XY").box(
            page_len, page_wid, page_thk,
            centered=(False, True, True)
        )
    
        # Rotation axis: the spine line (Y axis) passing through (0,0,0)
        spine_axis_start = (0, 0, 0)
        spine_axis_end   = (0, 1, 0)
    
        # Rotate two halves about the same spine axis in opposite directions
        left = page.rotate(spine_axis_start, spine_axis_end, +half_angle)
        right = page.rotate(spine_axis_start, spine_axis_end, -half_angle)
    
        # Union them into a single "open book" solid; they should touch only along the spine edge
        book = left.union(right)
    
        return book
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681053/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681053/gpt_generated.step')
