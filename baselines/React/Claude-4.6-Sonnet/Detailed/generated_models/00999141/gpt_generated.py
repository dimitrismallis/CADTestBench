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
        # Trapezoid dimensions
        bottom_length = 0.628103
        top_length = 0.240157
        height = 0.722001
        top_offset = 0.009237  # top edge shifted right from bottom center
        extrude_depth = 0.011084
        translate_x = -0.018474  # translate left
    
        # Define the four corners of the trapezoid
        # Bottom edge centered at x=0
        bl = (-bottom_length / 2, 0)
        br = (bottom_length / 2, 0)
        # Top edge centered at x=top_offset
        tl = (top_offset - top_length / 2, height)
        tr = (top_offset + top_length / 2, height)
    
        # Create the trapezoid profile using a closed wire
        result = (
            cq.Workplane("XY")
            .moveTo(bl[0], bl[1])
            .lineTo(br[0], br[1])
            .lineTo(tr[0], tr[1])
            .lineTo(tl[0], tl[1])
            .close()
            .extrude(extrude_depth)
            .translate((translate_x, 0, 0))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00999141/gpt_generated.stl')
