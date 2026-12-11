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
        plate_len = 120.0   # X
        plate_w   = 40.0    # Y
        plate_th  = 4.0     # Z
    
        cut_sq    = 14.0    # square size
        cut_rad   = 2.0     # corner radius
        margin_x  = 8.0
        margin_y  = 6.0
    
        # Place cutouts at the two corners along the +Y long edge
        y_edge = plate_w / 2.0
        x_left = -plate_len / 2.0
        x_right = plate_len / 2.0
    
        p1 = (x_left + margin_x + cut_sq / 2.0,  y_edge - margin_y - cut_sq / 2.0)
        p2 = (x_right - margin_x - cut_sq / 2.0, y_edge - margin_y - cut_sq / 2.0)
    
        # --- Base plate ---
        plate = cq.Workplane("XY").rect(plate_len, plate_w).extrude(plate_th)
    
        # --- Rounded-square cutout sketch (Sketch API does 2D corner fillets correctly) ---
        rounded_square = cq.Sketch().rect(cut_sq, cut_sq).vertices().fillet(cut_rad)
    
        # --- Apply two cutouts ---
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([p1, p2])
            .placeSketch(rounded_square)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998088/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998088/gpt_generated.step')
