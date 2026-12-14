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
        # Define dimensions
        rect_width = 10  # Width of the base rectangle
        rect_height = rect_width / 20  # Height is 1/20th of width
        square1_size = rect_width / 2  # First square size
        square2_size = square1_size * 0.9  # Second square slightly smaller
        extrude_depth = rect_width * 20  # Extrusion depth
    
        # Create the profile
        profile = (
            cq.Workplane("XY")
            # Start with the thin rectangle
            .moveTo(-rect_width/2, 0)
            .hLine(rect_width)  # Bottom edge
            .vLine(rect_height)  # Right side
            .hLine(-rect_width)  # Top edge
            .close()  # Left side
    
            # First square
            .moveTo(rect_width/2, rect_height)  # Bottom right corner of rectangle
            .hLine(-square1_size)  # Bottom edge of square
            .vLine(square1_size)  # Right side of square
            .hLine(square1_size)  # Top edge of square
            .close()  # Left side of square
    
            # Second square - adjusted to align bottom left with center line
            .moveTo(rect_width/2, rect_height + square1_size)  # Top right of first square
            .hLine(-square2_size)  # Bottom edge of second square
            .vLine(square2_size)  # Right side of second square
            .hLineTo(0)  # Top edge only to center line (x=0)
            .close()  # Left side of second square
        )
    
        # Extrude the profile
        final_result = profile.extrude(extrude_depth)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997040/gpt_generated.stl')
