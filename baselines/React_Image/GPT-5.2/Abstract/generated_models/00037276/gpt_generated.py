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
        R_big = 20.0
        R_small = 10.0
        center_dist = 2.0 * R_big   # approx diameter of big circle
        thickness = 8.0
    
        # Centers on X axis
        c1x, c1y = (-center_dist / 2.0, 0.0)  # big
        c2x, c2y = ( center_dist / 2.0, 0.0)  # small
        d = center_dist
        if d <= abs(R_big - R_small):
            raise ValueError("Circle centers too close to form external tangents.")
    
        # External tangent geometry
        alpha = math.acos((R_big - R_small) / d)
    
        # Tangency points (top/bottom) on each circle
        p1_top = (c1x + R_big * math.cos(alpha),  c1y + R_big * math.sin(alpha))
        p1_bot = (c1x + R_big * math.cos(alpha),  c1y - R_big * math.sin(alpha))
        p2_top = (c2x + R_small * math.cos(alpha), c2y + R_small * math.sin(alpha))
        p2_bot = (c2x + R_small * math.cos(alpha), c2y - R_small * math.sin(alpha))
    
        # Build the closed wire using path operations.
        # Use negative radius in radiusArc to force the larger (outer) arc.
        wp = (
            cq.Workplane("XY")
            .moveTo(*p1_top)
            .lineTo(*p2_top)                 # top tangent
            .radiusArc(p2_bot, -R_small)     # outer arc around small circle (top -> bottom)
            .lineTo(*p1_bot)                 # bottom tangent (small -> big)
            .radiusArc(p1_top, -R_big)       # outer arc around big circle (bottom -> top)
            .close()
        )
    
        result = wp.extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00037276/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00037276/gpt_generated.step')
