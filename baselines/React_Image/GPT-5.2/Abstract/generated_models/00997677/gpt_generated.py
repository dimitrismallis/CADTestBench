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
        top_len = 120.0   # overall length (X)
        top_wid = 50.0    # overall width (Y)
        top_thk = 4.0     # small extrusion thickness (Z)
    
        col_len = 25.0    # column footprint length (X)
        col_wid = 20.0    # column footprint width (Y)
        col_h   = 35.0    # column height (Z)
    
        end_margin = 10.0 # distance from each end of tabletop to column outer edge
    
        # Column center positions along X (symmetric about origin)
        col_x = (top_len / 2.0) - end_margin - (col_len / 2.0)
        pts = [(-col_x, 0), (col_x, 0)]
    
        # --- Model ---
        result = (
            cq.Workplane("XY")
            # tabletop (a rectangle sketch extruded by a small amount)
            .rect(top_len, top_wid)
            .extrude(top_thk)
            # two smaller rectangles on the top face, symmetrically placed, extruded as columns
            .faces(">Z")
            .workplane()
            .pushPoints(pts)
            .rect(col_len, col_wid)
            .extrude(col_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997677/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997677/gpt_generated.step')
