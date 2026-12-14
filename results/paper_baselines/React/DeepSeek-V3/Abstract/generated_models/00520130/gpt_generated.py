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
        main_size = 50  # Size of the main square
        groove_width = main_size / 5  # Width of grooves
        groove_length = main_size  # Same length as main square
        height = 10  # Extrusion height
    
        # Create main square and extrude up
        main_block = (
            cq.Workplane("XY")
            .rect(main_size, main_size)
            .extrude(height)
        )
    
        # Create left groove (extrude down)
        left_groove = (
            main_block.faces("<X").workplane(centerOption="CenterOfMass")
            .rect(groove_width, groove_length)
            .extrude(-height, combine=False)  # Extrude downward
        )
    
        # Create right groove (extrude down)
        right_groove = (
            main_block.faces(">X").workplane(centerOption="CenterOfMass")
            .rect(groove_width, groove_length)
            .extrude(-height, combine=False)  # Extrude downward
        )
    
        # Combine all parts
        final_result = main_block.cut(left_groove).cut(right_groove)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520130/gpt_generated.stl')
