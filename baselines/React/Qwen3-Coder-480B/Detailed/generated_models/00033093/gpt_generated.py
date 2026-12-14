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
    
        # Hole positions
        left_hole_distance_from_left = 0.252909
        right_hole_distance_from_right = 0.127776
        hole_distance_from_top = 0.595655
    
        # Create the base plate
        plate = cq.Workplane("XY").box(length, width, height)
    
        # Calculate hole positions relative to plate center
        # Plate is centered at (0,0,0)
        left_hole_x = -length/2 + left_hole_distance_from_left
        right_hole_x = length/2 - right_hole_distance_from_right
        # Y position is 0 (centered along width)
    
        # Create workplane on top face and place both holes at once
        plate_with_holes = (
            plate
            .faces(">Z")  # Select the top face
            .workplane()
            .pushPoints([(left_hole_x, 0), (right_hole_x, 0)])
            .hole(hole_diameter)
        )
    
        return plate_with_holes
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00033093/gpt_generated.stl')
