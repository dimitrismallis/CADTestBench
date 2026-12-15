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
        box_length = 50
        box_width = 30
        box_height = 10
        hole_radius = 10
        slit_width = 1
    
        # Create rectangular base
        result = cq.Workplane("XY").box(box_length, box_width, box_height)
    
        # Add circular hole in center
        result = result.faces(">Z").workplane().circle(hole_radius).cutThruAll()
    
        # Create wire-cut slit extending to edge (aligned with shorter side)
        slit_length = box_width/2  # Full distance to edge
        result = (
            result.faces(">Z")
            .workplane()
            .moveTo(0, 0)  # Start at hole center
            .lineTo(0, slit_length)  # Draw line to edge (Y direction for shorter side)
            .lineTo(slit_width, slit_length)  # Create width
            .lineTo(slit_width, 0)  # Back to hole
            .close()  # Complete the rectangle
            .cutThruAll()  # Cut through entire block
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00034100/gpt_generated.stl')
