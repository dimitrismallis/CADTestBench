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
        rect_length = 40
        rect_width = 30
        rect_height = 10
        trap_height = 20
        trap_top_width = 20  # Smaller parallel side (top of inverted trapezoid)
    
        # Create base rectangular block
        base = (
            cq.Workplane("XY")
            .box(rect_length, rect_width, rect_height)
            .edges("|Z").fillet(2)  # Round vertical edges
        )
    
        # Create inverted trapezoidal top section
        result = (
            base
            .faces(">Z").workplane()  # Move to top face of base
            .sketch()
            .trapezoid(rect_length, trap_top_width, 60)  # Base width, top width, angle (now properly inverted)
            .finalize()
            .extrude(trap_height)
            .edges(">Z").fillet(1)  # Round top edges
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00681760/gpt_generated.stl')
