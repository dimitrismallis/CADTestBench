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
        # --- Given dimensions (units as provided) ---
        D_big = 0.485133
        D_small = 0.157385
        total_len = 0.993343
        width = 0.243343
    
        Rb = D_big / 2.0
        Rs = D_small / 2.0
    
        # As described: center distance approximately equal to big diameter,
        # computed as (total length - sum of radii)
        center_dist = total_len - (Rb + Rs)
    
        # Place centers along X axis
        Cb = (0.0, 0.0)
        Cs = (center_dist, 0.0)
    
        # --- External tangent geometry for two circles (same-side tangents) ---
        # For circles at (0,0) and (d,0) with radii Rb (big) and Rs (small):
        # Let alpha = arccos((Rb - Rs)/d). Then tangency points are:
        # Big circle:  (Rb*cos(alpha),  ±Rb*sin(alpha))
        # Small circle:(d + Rs*cos(alpha), ±Rs*sin(alpha))
        d = center_dist
        # Guard against numeric issues
        val = (Rb - Rs) / d
        val = max(-1.0, min(1.0, val))
        alpha = math.acos(val)
    
        xb = Rb * math.cos(alpha)
        yb = Rb * math.sin(alpha)
        xs = d + Rs * math.cos(alpha)
        ys = Rs * math.sin(alpha)
    
        Pb_top = (xb,  yb)
        Ps_top = (xs,  ys)
        Pb_bot = (xb, -yb)
        Ps_bot = (xs, -ys)
    
        # Arc start/end angles (degrees) around each circle center
        ang_b_top = math.degrees(math.atan2(Pb_top[1] - Cb[1], Pb_top[0] - Cb[0]))
        ang_b_bot = math.degrees(math.atan2(Pb_bot[1] - Cb[1], Pb_bot[0] - Cb[0]))
        ang_s_top = math.degrees(math.atan2(Ps_top[1] - Cs[1], Ps_top[0] - Cs[0]))
        ang_s_bot = math.degrees(math.atan2(Ps_bot[1] - Cs[1], Ps_bot[0] - Cs[0]))
    
        # We will build the closed wire in this order:
        # Pb_top -> line to Ps_top -> arc on small from top to bottom (right side) ->
        # line to Pb_bot -> arc on big from bottom to top (left side) -> close
        #
        # For the small arc we want the "outer" (right) arc: from +angle to -angle via 0°
        # That is clockwise. Using threePointArc with a midpoint at 0° on small circle.
        small_mid = (Cs[0] + Rs, Cs[1])  # angle 0°
    
        # For the big arc we want the "outer" (left) arc: from bottom to top via 180°
        big_mid = (Cb[0] - Rb, Cb[1])    # angle 180°
    
        wp = cq.Workplane("XY")
    
        wire = (
            wp.moveTo(Pb_top[0], Pb_top[1])
              .lineTo(Ps_top[0], Ps_top[1])
              .threePointArc(small_mid, (Ps_bot[0], Ps_bot[1]))
              .lineTo(Pb_bot[0], Pb_bot[1])
              .threePointArc(big_mid, (Pb_top[0], Pb_top[1]))
              .close()
        )
    
        # Extrude into 3D
        result = wire.extrude(width)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00037276/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00037276/gpt_generated.step')
