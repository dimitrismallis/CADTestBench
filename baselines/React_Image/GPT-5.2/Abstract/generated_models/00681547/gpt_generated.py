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
        w = 60.0          # overall width of the original rectangle
        h = 40.0          # overall height of the original rectangle
        cut_l = 18.0      # how much to cut in from the top-left corner (along top edge)
        cut_r = 10.0      # how much to cut in from the top-right corner (along top edge)
        drop_l = 12.0     # how far down the left cut goes (along left edge)
        drop_r = 16.0     # how far down the right cut goes (along right edge)
        t = 3.0           # tile thickness (small extrusion)
    
        # Keep cuts valid
        cut_l = min(max(cut_l, 0.0), w * 0.45)
        cut_r = min(max(cut_r, 0.0), w * 0.45)
        drop_l = min(max(drop_l, 0.0), h * 0.9)
        drop_r = min(max(drop_r, 0.0), h * 0.9)
    
        # Define an irregular hexagon by "chopping" the top corners of a rectangle.
        # Rectangle corners would be: (-w/2,-h/2), (w/2,-h/2), (w/2,h/2), (-w/2,h/2)
        pts = [
            (-w/2, -h/2),                 # 1 bottom-left
            ( w/2, -h/2),                 # 2 bottom-right
            ( w/2,  h/2 - drop_r),        # 3 up right side
            ( w/2 - cut_r, h/2),          # 4 on top edge (right cut point)
            (-w/2 + cut_l, h/2),          # 5 on top edge (left cut point)
            (-w/2,  h/2 - drop_l),        # 6 down left side
        ]
    
        tile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(t)
        )
    
        return tile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681547/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681547/gpt_generated.step')
