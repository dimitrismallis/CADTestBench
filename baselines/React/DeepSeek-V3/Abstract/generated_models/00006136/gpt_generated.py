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
        # Create right triangle by drawing lines between points
        triangle = (
            cq.Workplane("XY")
            .moveTo(0, 0)      # Start at right angle vertex
            .lineTo(10, 0)     # Draw leg along X axis
            .lineTo(0, 10)     # Draw leg along Y axis
            .close()           # Close the path back to start
            .extrude(5)        # Extrude 5mm in Z direction
        )
        return triangle
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00006136/gpt_generated.stl')
