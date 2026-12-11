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
        w = 10.0                 # base rectangle width
        h = w / 20.0             # thin base rectangle height
        s1 = 0.5 * w             # first square side (about half the rectangle width)
        s2 = 0.85 * s1           # second square side (just smaller than first)
        depth = 20.0 * w         # extrusion depth (~20x base width)
    
        # Coordinate system: sketch in XY, extrude along +Z
        # Base rectangle spans x=[-w/2, +w/2], y=[0, h]
        xL, xR = -w / 2.0, w / 2.0
    
        # First square: bottom-right coincident with (xR, h)
        # So it spans x=[xR - s1, xR], y=[h - s1, h]
        # And its bottom-left lies on x=0 (centerline), because xR - s1 = 0 when s1 = w/2
        y1_bot = h - s1
        y1_top = h
    
        # Second (smaller) square: bottom-right coincident with top-right of first square: (xR, y1_top)
        # Spans x=[xR - s2, xR], y=[y1_top, y1_top + s2]
        y2_top = y1_top + s2
    
        # Trace outer boundary CCW starting at bottom-left of base rectangle
        profile = (
            cq.Workplane("XY")
            .moveTo(xL, 0)
            .lineTo(xR, 0)           # bottom edge of base
            .lineTo(xR, y2_top)      # up right side (covers base + both stacked squares)
            .lineTo(xR - s2, y2_top) # left along top of second square
            .lineTo(xR - s2, y1_top) # down left side of second square to top of first
            .lineTo(xR - s1, y1_top) # left along top of first square
            .lineTo(xR - s1, y1_bot) # down left side of first square to its bottom
            .lineTo(xL, y1_bot)      # left along the exposed top of the base rectangle
            .close()
        )
    
        result = profile.extrude(depth)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997040/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997040/gpt_generated.step')
