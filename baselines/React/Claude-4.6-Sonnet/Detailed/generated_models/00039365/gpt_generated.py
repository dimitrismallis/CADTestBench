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
        # Parallelogram points
        p1 = (0.6147, 0)
        p2 = (1.500795, 0)
        p3 = (0.886095, 0.354438)
        p4 = (0, 0.354438)
    
        extrude_height = 0.425326
    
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
    
        # Calculate center of parallelogram
        cx = (p1[0] + p2[0] + p3[0] + p4[0]) / 4.0
        cy = (p1[1] + p2[1] + p3[1] + p4[1]) / 4.0
    
        # Square hole dimensions
        sq_w = 0.306589
        sq_h = 0.25874
    
        # Cut the square hole through the entire height
        result = (
            parallelogram
            .faces(">Z")
            .workplane()
            .center(cx, cy)
            .rect(sq_w, sq_h)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00039365/gpt_generated.stl')
