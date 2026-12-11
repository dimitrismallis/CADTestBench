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
        # Main dimensions
        length = 1.125
        width = 1.5
        height = 0.039474
    
        # Hole dimensions and positions
        hole_diameter = 0.059211
        length_inset = 0.108553
        width_inset = 0.098684
    
        # Create the base rectangle
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        # Add the holes on the left side
        result = (
            result.faces(">Z")
            .workplane()
            .pushPoints([
                (-length/2 + length_inset, width/2 - width_inset),  # Top hole
                (-length/2 + length_inset, -width/2 + width_inset)  # Bottom hole
            ])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670454/gpt_generated.stl')
