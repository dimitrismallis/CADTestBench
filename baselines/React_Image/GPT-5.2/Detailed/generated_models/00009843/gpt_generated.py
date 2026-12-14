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
        # --- Parameters (units as given) ---
        h1 = 0.75
        h2 = 0.75
        h3 = 0.75
    
        # Part 1: base rectangular prism
        L1 = 1.40217   # X length
        W1 = 0.062517  # Y width
    
        # Part 2: second rectangular prism (should be slightly smaller in width than part 1)
        L2 = 1.27174
        W2_given = 0.103421
    
        # Enforce the "slightly smaller than first" constraint for width (Y dimension)
        # while still respecting the provided dimension as an upper bound if it is already smaller.
        W2 = min(W2_given, W1 * 0.92)
    
        # Part 3: isosceles trapezoid prism on top of part 2
        base_w = 1.33696            # along X
        top_w = base_w * 0.92       # "slightly smaller than the base"
        side_angle_deg = 72.0       # angle at the base (between base and leg)
    
        # Compute trapezoid height (along Y) from angle and (base-top)/2 offset in X
        dx = (base_w - top_w) / 2.0
        trap_h = max(0.01, dx * math.tan(math.radians(side_angle_deg)))
    
        # Ensure trapezoid width is slightly longer than the width (length in X) of the second rectangle
        if base_w <= L2:
            base_w = L2 * 1.02
            top_w = base_w * 0.92
            dx = (base_w - top_w) / 2.0
            trap_h = max(0.01, dx * math.tan(math.radians(side_angle_deg)))
    
        # --- Build geometry ---
        base = cq.Workplane("XY").rect(L1, W1).extrude(h1)
    
        mid = (
            cq.Workplane("XY", origin=(0, 0, h1))
            .rect(L2, W2)
            .extrude(h2)
        )
    
        # Trapezoid profile in XY at top of mid part (z = h1 + h2)
        z3 = h1 + h2
        x0 = base_w / 2.0
        x1 = top_w / 2.0
        yb = -trap_h / 2.0
        yt =  trap_h / 2.0
    
        trap = (
            cq.Workplane("XY", origin=(0, 0, z3))
            .polyline([
                (-x0, yb),
                ( x0, yb),
                ( x1, yt),
                (-x1, yt),
            ])
            .close()
            .extrude(h3)
        )
    
        final_result = base.union(mid).union(trap)
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00009843/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00009843/gpt_generated.step')
