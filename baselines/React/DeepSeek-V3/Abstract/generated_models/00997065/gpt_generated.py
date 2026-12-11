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
        square_size = 20  # Size of the main square
        rect_width = 2    # Width of small rectangles
        rect_height = 4   # Height of small rectangles (twice the width)
        extrude_depth = 5 # Depth of final extrusion
    
        # Create the main square
        result = (
            cq.Workplane("XY")
            .rect(square_size, square_size)  # Main square
            # Add left rectangle (centered vertically, starting at left edge)
            .moveTo(-square_size/2 - rect_width/2, 0)
            .rect(rect_width, rect_height, centered=(True, True))
            # Add right rectangle (centered vertically, starting at right edge)
            .moveTo(square_size/2 + rect_width/2, 0)
            .rect(rect_width, rect_height, centered=(True, True))
            # Extrude the combined profile
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997065/gpt_generated.stl')
