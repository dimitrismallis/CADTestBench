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
        column_width = 0.416667      # Width of upright columns
        horizontal_width = 0.083333  # Width of horizontal section
        extrude_height = 0.475       # Height to extrude the U-shape
        hole_diameter = 0.1375
    
        # Create U-shaped profile using lines
        result = (
            cq.Workplane("XY")
            # Start at bottom left corner
            .moveTo(0, 0)
            # Draw the U shape counter-clockwise
            .hLine(column_width)           # Bottom of left column
            .vLine(horizontal_width)       # Up the left side of left column
            .hLine(horizontal_width)       # Across the bottom connector
            .vLine(extrude_height - horizontal_width)  # Up the right side of left column
            .hLine(column_width)           # Top connector between columns
            .vLine(-(extrude_height - horizontal_width))  # Down the left side of right column
            .hLine(horizontal_width)       # Across the bottom connector
            .vLine(-horizontal_width)      # Down the right side of right column
            .hLine(column_width)           # Bottom of right column
            .vLine(extrude_height)         # Up the right side
            .hLine(-column_width)          # Top of right column
            .vLine(-horizontal_width)      # Down into connector
            .hLine(-horizontal_width)      # Back across connector
            .vLine(horizontal_width)       # Up into left column
            .hLine(-column_width)          # Top of left column
            .vLine(-extrude_height)        # Down the left side
            .close()                       # Close the shape
            .extrude(extrude_height)       # Extrude to create 3D object
        )
    
        # Create a hole in the center of the horizontal surface (top face)
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(column_width + horizontal_width/2, extrude_height/2)
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00996001/gpt_generated.stl')
