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
        rect_len = 0.75
        rect_wid = 0.75
        semi_d   = 0.75
        semi_r   = semi_d / 2.0
    
        height   = 0.16071
    
        hole_d   = 0.267857
        hole_r   = hole_d / 2.0
    
        # Build two closed wires on the same workplane, then combine (2D union) into one face.
        # Rectangle centered at (0, rect_wid/2) so its bottom edge is at y=0.
        wp2d = (
            cq.Workplane("XY")
            .center(0, rect_wid / 2.0)
            .rect(rect_len, rect_wid)     # pending wire #1
            .center(0, -rect_wid / 2.0)   # back to origin
            .circle(semi_r)               # pending wire #2 (full circle at origin)
            .combine()                    # union wires into a single face
        )
    
        tag = wp2d.extrude(height)
    
        # Cut hole at center of semicircle (origin)
        tag = (
            tag.faces(">Z")
            .workplane(centerOption="ProjectedOrigin")
            .circle(hole_r)
            .cutThruAll()
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00031303/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00031303/gpt_generated.step')
