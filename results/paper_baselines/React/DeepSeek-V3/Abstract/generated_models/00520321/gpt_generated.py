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
        # Base dimensions
        width = 10
        length = 2 * width
        height = 5
    
        # Stud dimensions (1/4 of base)
        stud_diameter = width / 2
        stud_height = height / 2
        stud_inner_diameter = stud_diameter * 0.6  # Inner hollow part
    
        # Create base block with filleted edges
        block = (
            cq.Workplane("XY")
            .box(length, width, height)
            .edges("|Z").fillet(0.5)  # Fillet vertical edges
        )
    
        # Create studs
        studs = (
            block.faces(">Z").workplane()
            .rarray(length/2, 1, 2, 1)  # Two studs spaced along length
            .circle(stud_diameter/2)
            .extrude(stud_height)
            .faces(">Z").edges().chamfer(0.2)  # Chamfer stud edges
            .faces("<Z[-2]").workplane()  # Select bottom of studs
            .circle(stud_inner_diameter/2)
            .cutThruAll()  # Create hollow center
        )
    
        return studs
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520321/gpt_generated.stl')
