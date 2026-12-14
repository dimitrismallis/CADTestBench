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
        outer_length = 1.5
        outer_width = 1.5
        padding = 0.17649
        height = 0.00265
    
        inner_length = outer_length - 2 * padding
        inner_width = outer_width - 2 * padding
    
        # Create the outer rectangle, then subtract the inner rectangle to form a frame
        frame = (
            cq.Workplane("XY")
            .rect(outer_length, outer_width)
            .extrude(height)
            .faces(">Z")
            .workplane()
            .rect(inner_length, inner_width)
            .cutThruAll()
        )
    
        return frame
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00038614/gpt_generated.stl')
