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
        # Define parameters
        square_size = 20.0
        rect_width = 2.0
        rect_height = 4.0  # 2 * width
        extrude_depth = 2.0
    
        # Create a closed profile using the fluent API
        # Start at bottom left corner and trace the perimeter
        profile = (
            cq.Workplane("XY")
            .moveTo(-square_size/2, -square_size/2)  # Start at bottom left
            .lineTo(-square_size/2, -rect_height/2)  # Up to start of left rectangle
            .lineTo(-square_size/2 - rect_width, -rect_height/2)  # Left to rectangle start
            .lineTo(-square_size/2 - rect_width, rect_height/2)  # Up
            .lineTo(-square_size/2, rect_height/2)  # Right back to square
            .lineTo(-square_size/2, square_size/2)  # Continue up square edge
            .lineTo(square_size/2, square_size/2)  # Top of square
            .lineTo(square_size/2, rect_height/2)  # Down to start of right rectangle
            .lineTo(square_size/2 + rect_width, rect_height/2)  # Right to rectangle start
            .lineTo(square_size/2 + rect_width, -rect_height/2)  # Down
            .lineTo(square_size/2, -rect_height/2)  # Left back to square
            .lineTo(square_size/2, -square_size/2)  # Continue down square edge
            .close()  # Close the profile
        )
    
        # Extrude the profile
        result = profile.extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997065/gpt_generated.stl')
