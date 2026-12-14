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
        side = 10  # side length of the square
        extrusion_length = 2 * side  # twice the side length = 20mm
    
        result = (
            cq.Workplane("XY")
            .rect(side, side)
            .extrude(extrusion_length)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520974/gpt_generated.stl')
