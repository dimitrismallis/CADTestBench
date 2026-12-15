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
        # Define trapezoid dimensions
        bottom_length = 0.628103
        top_length = 0.240157
        height = 0.722001
        shift_right = 0.009237
        extrude_depth = 0.011084
        final_shift_left = 0.018474
    
        # Calculate vertex coordinates
        # Bottom vertices (centered at origin)
        bottom_left_x = -bottom_length / 2
        bottom_right_x = bottom_length / 2
        bottom_y = 0
    
        # Top vertices (shifted right by shift_right)
        top_center_x = shift_right
        top_left_x = top_center_x - top_length / 2
        top_right_x = top_center_x + top_length / 2
        top_y = height
    
        # Create the trapezoid sketch
        trapezoid = (
            cq.Workplane("XY")
            .moveTo(bottom_left_x, bottom_y)  # Start at bottom left
            .lineTo(top_left_x, top_y)        # Line to top left
            .lineTo(top_right_x, top_y)       # Line to top right
            .lineTo(bottom_right_x, bottom_y) # Line to bottom right
            .close()                          # Close the shape
        )
    
        # Extrude the trapezoid
        plate = trapezoid.extrude(extrude_depth)
    
        # Translate the plate to center it properly
        final_plate = plate.translate((-final_shift_left, 0, 0))
    
        return final_plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00999141/gpt_generated.stl')
