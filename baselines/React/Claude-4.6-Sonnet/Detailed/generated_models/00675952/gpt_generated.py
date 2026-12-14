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
        # Trapezoid parameters
        base_length = 1.49593
        top_length = 0.910569
        height = 0.382114
        x_shift = 0.026423
        extrude_width = 0.589754
    
        # Compute trapezoid vertices (in XY plane, centered with x_shift)
        half_base = base_length / 2
        half_top = top_length / 2
    
        # Vertices of the trapezoid
        bl = (x_shift - half_base, 0)       # bottom left
        br = (x_shift + half_base, 0)       # bottom right
        tr = (x_shift + half_top, height)   # top right
        tl = (x_shift - half_top, height)   # top left
    
        # Create the trapezoidal profile using a closed wire in XY plane
        result = (
            cq.Workplane("XY")
            .moveTo(bl[0], bl[1])
            .lineTo(br[0], br[1])
            .lineTo(tr[0], tr[1])
            .lineTo(tl[0], tl[1])
            .close()
            .extrude(extrude_width)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00675952/gpt_generated.stl')
