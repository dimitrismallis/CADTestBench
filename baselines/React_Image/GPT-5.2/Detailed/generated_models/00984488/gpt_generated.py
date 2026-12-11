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
        s = 0.86802
        r = s / 2.0
        h = 0.152284
    
        # Base square (centered at origin). Its top edge is at y = +r.
        sq = cq.Sketch().rect(s, s).assemble()
    
        # Full circle centered on the top edge line (0, +r)
        circ = cq.Sketch().circle(r).assemble().moved(y=r)
    
        # Subtract a rectangle covering the lower half of that circle:
        # width = 2r, height = r, centered at y = r - r/2 = r/2
        lower_half_mask = cq.Sketch().rect(2 * r, r).assemble().moved(y=r / 2.0)
    
        # Build the final 2D region: square + (circle - lower_half_mask)
        sk = (
            cq.Sketch()
            .face(sq, mode="a")
            .face(circ, mode="a")
            .face(lower_half_mask, mode="s")
            .assemble()
        )
    
        result = cq.Workplane("XY").placeSketch(sk).extrude(h)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00984488/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00984488/gpt_generated.step')
