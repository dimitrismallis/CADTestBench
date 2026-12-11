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
        # --- Parameters ---
        width = 40.0       # overall heart width (approx)
        height = 36.0      # overall heart height (approx)
        thickness = 12.0   # extrusion thickness
    
        # Coordinate system: XY sketch, Z up extrusion
        x = width / 2.0
        y = height
    
        bottom = (0.0, -y / 2.0)
        top_center = (0.0, y / 2.0)
    
        # Control points for the right half boundary (bottom -> right bulge -> top center)
        pts_right = [
            bottom,
            (0.30 * x, -0.15 * y),
            (0.95 * x, 0.05 * y),
            (0.85 * x, 0.45 * y),
            (0.35 * x, 0.55 * y),
            top_center,
        ]
    
        wp = cq.Workplane("XY")
    
        # Build open spline up the right side
        w = wp.moveTo(*pts_right[0]).spline(pts_right[1:])
    
        # Mirror by creating a left-side spline back down to the bottom, then close
        pts_left = [(-px, py) for (px, py) in reversed(pts_right)]
        heart_profile = w.spline(pts_left[1:]).close()
    
        # Extrude to make 3D heart
        result = heart_profile.extrude(thickness)
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00857821/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00857821/gpt_generated.step')
