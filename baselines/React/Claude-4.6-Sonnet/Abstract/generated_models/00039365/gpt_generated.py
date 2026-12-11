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
        # Parameters
        # Parallelogram: base width, height (slant), and offset
        base_width = 60.0
        para_height = 40.0
        slant_offset = 15.0  # horizontal offset for the top edge
        extrude_height = 10.0
    
        # Square hole parameters
        square_side = 15.0
    
        # Define parallelogram vertices (in 2D, on XY plane)
        # Bottom-left, Bottom-right, Top-right, Top-left
        p1 = (0, 0)
        p2 = (base_width, 0)
        p3 = (base_width + slant_offset, para_height)
        p4 = (slant_offset, para_height)
    
        # Create the parallelogram by drawing its outline
        parallelogram = (
            cq.Workplane("XY")
            .moveTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .lineTo(p4[0], p4[1])
            .close()
            .extrude(extrude_height)
        )
    
        # Center of the parallelogram (approximate centroid)
        cx = (p1[0] + p2[0] + p3[0] + p4[0]) / 4.0
        cy = (p1[1] + p2[1] + p3[1] + p4[1]) / 4.0
    
        # Cut a square hole through the parallelogram
        # The square is centered at the centroid of the parallelogram
        result = (
            parallelogram
            .faces(">Z")
            .workplane()
            .center(cx, cy)
            .rect(square_side, square_side)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00039365/gpt_generated.stl')
