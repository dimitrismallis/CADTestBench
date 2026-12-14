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
        # Dimensions in meters
        base_width_m = 0.767871
        top_width_m = 1.04978
        height_m = 0.576632
        length_m = 0.012814
    
        # Convert to mm
        base_width = base_width_m * 1000
        top_width = top_width_m * 1000
        height = height_m * 1000
        length = length_m * 1000
    
        # Vertices of the isosceles trapezoid in the YZ plane, centered at (0,0)
        # (Y, Z) coordinates
        bl = (-base_width/2, -height/2)   # Bottom left
        br = (base_width/2, -height/2)    # Bottom right
        tr = (top_width/2, height/2)      # Top right
        tl = (-top_width/2, height/2)     # Top left
    
        # Draw the trapezoid on the YZ plane, extrude along X
        result = (
            cq.Workplane("YZ")
            .polyline([bl, br, tr, tl])
            .close()
            .extrude(length, both=False)
            .translate((-length/2, 0, 0))  # Center along X
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520570/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520570/gpt_generated.step')
