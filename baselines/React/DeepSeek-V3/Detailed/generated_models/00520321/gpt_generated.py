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
        # Dimensions
        length = 1.23418
        width = 0.617188  # half of length
        height = 0.75
        stud_diameter = 0.380469
        stud_height = 0.140625
        padding = 0.118359
    
        # Calculate stud positions
        stud_spacing = length - 2 * padding - stud_diameter
        stud_x_offset = stud_spacing / 2
    
        # Create base block
        block = cq.Workplane("XY").box(length, width, height)
    
        # Add studs on bottom
        result = (
            block.faces("<Z").workplane()
            .pushPoints([(-stud_x_offset, 0), (stud_x_offset, 0)])
            .circle(stud_diameter/2)
            .extrude(stud_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520321/gpt_generated.stl')
