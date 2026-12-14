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
        L = 1.5
        W = 0.40625
        H = 0.023438
    
        hole_d = 0.046875
    
        side_pad  = 0.048699
        width_pad = 0.039062
        left_pad  = 0.242188
        right_pad = 0.242228
    
        # --- Base plate (centered on XY, symmetric about origin) ---
        part = cq.Workplane("XY").box(L, W, H, centered=(True, True, True))
    
        # Coordinate helpers (since plate is centered)
        x_left_edge  = -L / 2
        x_right_edge =  L / 2
        y_center = 0.0
    
        # Hole positions (triangular pattern)
        # One hole near left end, centered along width
        x1 = x_left_edge + left_pad
        y1 = y_center
    
        # Two holes near right end, symmetric about width center, inset from side edges
        x2 = x_right_edge - right_pad
        y_off = (W / 2) - side_pad
        x3, y3 = x2, -y_off
        x2, y2 = x2,  y_off
    
        # Optional: apply the provided width padding as an additional inward shift from sides
        # If you interpret width_pad as a further reduction from the side edges, uncomment:
        # y_off = (W / 2) - side_pad - width_pad
        # y2, y3 = y_off, -y_off
    
        # Cut holes through all
        part = (
            part
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x1, y1), (x2, y2), (x3, y3)])
            .hole(hole_d)
        )
    
        # Translate so bottom face is at Z=0
        part = part.translate((0, 0, H / 2))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996473/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00996473/gpt_generated.step')
