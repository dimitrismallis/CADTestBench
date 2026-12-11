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
        rect_length = 0.345
        rect_width = 0.0024
        rod_height = rect_length * 3  # Exactly 3 times rectangle length
    
        # Create the base rectangle
        base = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(0.01)  # Small extrusion for the base
        )
    
        # Add the vertical rod at one corner
        result = (
            base.faces(">Z")
            .vertices("<X and <Y")  # Select one corner vertex
            .workplane()
            .rect(0.00375, 0.0075)  # Cross-section of the rod
            .extrude(rod_height)  # Now using correct calculated height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00019066/gpt_generated.stl')
