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
        # ---- Parameters (mm) ----
        L1 = 30.0
        L2 = 40.0  # center equilateral side length
        L3 = 35.0
    
        # Side peaks (acute scalene via off-center apex)
        h_left = 22.0
        h_right = 18.0
        x_peak_left = 12.0          # within [0, L1]
        x_peak_right_offset = 20.0  # within [0, L3] from start of right base
    
        # Center equilateral triangle height
        h_center = (math.sqrt(3) / 2.0) * L2
    
        # X positions along baseline
        x0 = 0.0
        x1 = L1
        x2 = L1 + L2
        x3 = L1 + L2 + L3
    
        x_peak_center = x1 + L2 / 2.0
        x_peak_right = x2 + x_peak_right_offset
    
        thickness = 20.0
    
        # ---- Single silhouette polygon (one closed wire) ----
        # Go along the "ridge" left->right, then close back to start with baseline edge.
        ridge_pts = [
            (x0, 0.0),
            (x_peak_left, h_left),
            (x1, 0.0),
            (x_peak_center, h_center),
            (x2, 0.0),
            (x_peak_right, h_right),
            (x3, 0.0),
        ]
    
        # Create the closed profile wire
        profile = (
            cq.Workplane("XY")
            .moveTo(*ridge_pts[0])
            .polyline(ridge_pts[1:])
            .lineTo(x0, 0.0)
            .close()
        )
    
        # Extrude into a single solid
        solid = profile.extrude(thickness)
    
        # Center it around X for nicer orientation (optional)
        solid = solid.translate((-(x3 - x0) / 2.0, 0.0, 0.0))
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00671898/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00671898/gpt_generated.step')
