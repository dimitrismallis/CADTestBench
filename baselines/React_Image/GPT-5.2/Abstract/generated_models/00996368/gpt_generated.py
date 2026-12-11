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
        rect_len = 90.0   # rectangle length along X (long edge)
        rect_w   = 40.0   # rectangle width along Y
        thick    = 12.0   # extrusion height
    
        # Semi-hexagon parameters
        attach_len = (2.0 / 3.0) * rect_len  # must be 2/3 of rectangle length
        depth = 18.0                         # protrusion beyond rectangle in +Y
        cham = 12.0                          # taper at ends
    
        cham = max(0.1, min(cham, attach_len / 2.0 - 0.1))
    
        # Coordinate system: rectangle is corner-based for clarity
        # Rectangle spans X=[0, rect_len], Y=[0, rect_w]
        y_top = rect_w
        y_out = rect_w + depth
    
        # Semi-hex outer polygon (6 vertices, CCW), attached along long base on rectangle top:
        semihex_pts = [
            (0.0, y_top),
            (attach_len, y_top),
            (attach_len - cham, y_out),
            (attach_len * 0.5, y_out + cham * 0.25),  # small peak for "hex-like" cap
            (cham, y_out),
            (0.0, y_top),
        ]
    
        wp = cq.Workplane("XY")
    
        # Build two closed wires then combine into a single face
        prof = (
            wp
            # Rectangle wire (drawn from lower-left corner)
            .moveTo(0, 0)
            .lineTo(rect_len, 0)
            .lineTo(rect_len, rect_w)
            .lineTo(0, rect_w)
            .close()
            # Semi-hex wire
            .moveTo(*semihex_pts[0])
            .polyline(semihex_pts[1:])  # includes last point equal to first; OK but we can still close
            .close()
            # Fuse wires into a single face
            .combine()
        )
    
        result = prof.extrude(thick)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00996368/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00996368/gpt_generated.step')
