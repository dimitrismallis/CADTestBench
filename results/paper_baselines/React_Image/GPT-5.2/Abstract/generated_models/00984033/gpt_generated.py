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
        L = 120.0   # plate length (X)
        W = 60.0    # plate width  (Y)
        T = 6.0     # plate thickness (Z)
    
        hole_d = 8.0
        hole_pitch = 18.0  # spacing along length (X)
    
        # place holes near the top-left corner of the top face
        edge_margin_x = 16.0  # distance from left edge (X min)
        edge_margin_y = 12.0  # distance from top edge  (Y max)
    
        # Compute hole center positions in XY coordinates of the plate (plate centered at origin)
        x_left_edge = -L / 2.0
        y_top_edge =  W / 2.0
    
        x0 = x_left_edge + edge_margin_x
        y0 = y_top_edge - edge_margin_y
    
        pts = [(x0 + i * hole_pitch, y0) for i in range(3)]
    
        # --- Model ---
        plate = cq.Workplane("XY").rect(L, W).extrude(T)
    
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .circle(hole_d / 2.0)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00984033/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00984033/gpt_generated.step')
