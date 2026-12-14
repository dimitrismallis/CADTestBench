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
        # Base rectangle dims on XY
        Lx = 0.043025     # "length" -> use along X
        Wy = 0.985934     # "width"  -> use along Y
        H  = 1.39258      # extrude in Z
    
        # Prompt-provided formulas
        top_edge_len_y = H - 1.19693               # remaining top edge length
        cut_in_x = (Wy - 0.563939) / 2.0           # cut width from the side edges
    
        # Clamp to maintain valid geometry
        top_edge_len_y = max(0.0, min(top_edge_len_y, Wy))
        cut_in_x = max(0.0, min(cut_in_x, Lx / 2.0))
    
        # Rectangle extents (centered)
        xL, xR = -Lx / 2.0, Lx / 2.0
        yB, yT = -Wy / 2.0, Wy / 2.0
    
        # After cutting top corners, the top edge is centered in Y with length top_edge_len_y
        yTopL = -top_edge_len_y / 2.0
        yTopR =  top_edge_len_y / 2.0
    
        # Cut in from left/right edges by cut_in_x, meeting the top at yTopL/yTopR
        xCutL = xL + cut_in_x
        xCutR = xR - cut_in_x
    
        # Hexagon vertices (clockwise), cutting off the two top corners (at y=yT)
        pts = [
            (xL, yB),         # bottom-left
            (xR, yB),         # bottom-right
            (xR, yT),         # top-right original corner (will be "cut off" by next segment)
            (xCutR, yTopR),   # after cut on right side into top edge
            (xCutL, yTopL),   # after cut on left side into top edge
            (xL, yT),         # top-left original corner (will be "cut off" by previous segment)
        ]
    
        # Build and extrude
        result = (
            cq.Workplane("XY")
            .polyline(pts).close()
            .extrude(H)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681547/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681547/gpt_generated.step')
