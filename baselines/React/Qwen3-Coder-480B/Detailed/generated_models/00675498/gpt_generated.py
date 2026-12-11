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
        rect_length = 0.75
        rect_width = 0.664347
        trap_height = 0.374227
        trap_base1 = 0.280836  # shorter base
        trap_base2 = 0.562673  # longer base (should match rectangle width for attachment)
        extrude_depth = 0.664347
    
        # Note: The problem states the longer base should attach to the rectangle,
        # but the longer base (0.562673) doesn't match the rectangle width (0.664347).
        # I'll assume we center the trapezoid's longer base on the rectangle's end.
    
        # Create sketch
        s = cq.Sketch()
    
        # Add rectangle centered at origin
        s = s.rect(rect_length, rect_width)
    
        # Add trapezoid attached to the right side of rectangle
        # Rectangle spans from -rect_length/2 to +rect_length/2 in x
        # and from -rect_width/2 to +rect_width/2 in y
    
        # Trapezoid points (right trapezoid attached to right edge of rectangle)
        # Coordinates relative to center of the overall shape
        x_right_edge = rect_length / 2
    
        # For a right trapezoid with longer base at bottom, attached to right edge:
        # Points going counter-clockwise:
        trap_points = [
            (x_right_edge, -trap_base2/2),  # Bottom left (attached to rectangle)
            (x_right_edge + trap_height, -trap_base1/2),  # Bottom right
            (x_right_edge + trap_height, trap_base1/2),   # Top right
            (x_right_edge, trap_base2/2)    # Top left (attached to rectangle)
        ]
    
        # Add trapezoid to sketch
        s = s.polygon(trap_points)
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00675498/gpt_generated.stl')
