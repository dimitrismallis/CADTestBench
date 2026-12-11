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
        # Define base dimensions
        width = 20
        length = width * 2  # twice the width
        height = 10
    
        # Create the main rectangular prism
        base = cq.Workplane("XY").box(length, width, height)
    
        # Define cylinder dimensions (1/4 size of prism)
        cyl_diameter = width / 4  # 5
        cyl_height = height / 4    # 2.5
    
        # Create cylinders and position them at the bottom center
        # Use pushPoints to place both cylinders symmetrically
        result = (
            base
            .faces("<Z")  # Select bottom face
            .workplane()
            .pushPoints([(-length/4, 0), (length/4, 0)])  # Two symmetric points along length axis
            .circle(cyl_diameter/2)
            .extrude(-cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520321/gpt_generated.stl')
