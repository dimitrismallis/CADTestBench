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
        # ---- Parameters (units as given) ----
        H = 0.103604
        L = 0.725228
    
        y_q = L / 4.0 + 0.0155
    
        # Vertex list exactly as specified (in order around the perimeter)
        pts = [
            (0.0, 0.0),
            (L, 0.0),
            (0.932436, y_q),
            (1.05676, L / 2.0),
            (0.932436, L - y_q),
            (L, L),
            (0.0, L),
        ]
    
        # ---- Build 2D profile and extrude ----
        wp = cq.Workplane("XY").moveTo(*pts[0])
        for p in pts[1:]:
            wp = wp.lineTo(*p)
        profile = wp.close()
    
        solid = profile.extrude(H)
    
        # ---- Orientation transforms ----
        # The prompt asks to "translate and rotate for proper orientation" but does not
        # provide explicit transform targets. Apply a reasonable, deterministic orientation:
        # - rotate so extrusion axis (+Z) becomes +X (i.e., stand it on its side)
        # - translate so the minimum corner sits at the origin (0,0,0)
        oriented = solid.rotate((0, 0, 0), (0, 1, 0), -90)
    
        bb = oriented.val().BoundingBox()
        oriented = oriented.translate((-bb.xmin, -bb.ymin, -bb.zmin))
    
        return oriented
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00039777/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00039777/gpt_generated.step')
