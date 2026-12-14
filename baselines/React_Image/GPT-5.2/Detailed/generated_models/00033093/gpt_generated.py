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
        # Plate dimensions
        L = 1.16102   # X length
        W = 0.0729    # Y width
        H = 1.5       # Z height
    
        # Hole specs
        hole_d = 0.072899
    
        # Hole placement
        left_from_left = 0.252909
        right_from_right = 0.127776
        from_top = 0.595655
    
        # Compute hole center x coordinates (centered base solid)
        x_left = -L/2 + left_from_left
        x_right = L/2 - right_from_right
    
        # Slight symmetric offset from Y centerline
        y_off = W / 4.0
    
        # Build plate
        plate = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # Create holes from the top face, along -Z
        # Move down from top face by from_top to locate hole centers
        depth = H + 1.0  # ensure thru regardless of internal reference
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .workplane(offset=-from_top)
            .pushPoints([(x_left, +y_off), (x_right, -y_off)])
            .hole(hole_d, depth=depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00033093/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00033093/gpt_generated.step')
