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
        rect_w = 0.399631
        rect_h = 0.091591
        extrude_h = 0.133054
    
        bump_len = rect_w * (2.0 / 3.0)
        bump_max_width = 0.188808  # protrusion outward from the long edge
    
        # Rectangle extents centered at origin
        xL = -rect_w / 2.0
        xR =  rect_w / 2.0
        yB = -rect_h / 2.0
        yT =  rect_h / 2.0
    
        # Bump on the top edge, starting at left end, spanning 2/3 of width
        xb0 = xL
        xb1 = xL + bump_len
        xc = (xb0 + xb1) / 2.0
        dx = xb1 - xb0
    
        # Bump vertices (left-to-right)
        p0 = (xb0, yT)
        p1 = (xc - 0.30 * dx, yT + bump_max_width)
        p2 = (xc,             yT + bump_max_width)
        p3 = (xc + 0.30 * dx, yT + bump_max_width)
        p4 = (xb1, yT)
    
        # Single closed outer boundary, no duplicate consecutive points
        outline = [
            (xL, yB),   # bottom-left
            (xR, yB),   # bottom-right
            (xR, yT),   # top-right
            p4,         # along top edge to bump end
            p3, p2, p1, # around bump
            p0,         # bump start at top edge (also top-left corner)
            # then close() will connect back to (xL, yB) via the left edge
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(outline)
            .close()
            .extrude(extrude_h)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996368/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996368/gpt_generated.step')
