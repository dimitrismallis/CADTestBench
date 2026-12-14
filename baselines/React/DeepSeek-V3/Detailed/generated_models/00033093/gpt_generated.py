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
        length = 1.16102
        width = 0.0729
        height = 1.5
        hole_diameter = 0.072899
    
        # Hole positions from edges
        left_hole_offset = 0.252909
        right_hole_offset = 0.127776
        hole_y_offset = 0.595655
    
        # Create the base plate
        plate = cq.Workplane("XY").box(length, width, height)
    
        # Calculate y position (offset from top is height/2 - hole_y_offset)
        y_pos = height/2 - hole_y_offset
    
        # Add holes on top face with correct y offset
        plate = (
            plate.faces(">Z").workplane()
            .pushPoints([
                (-length/2 + left_hole_offset, y_pos),  # Left hole
                (length/2 - right_hole_offset, y_pos)   # Right hole
            ])
            .hole(hole_diameter)
        )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00033093/gpt_generated.stl')
