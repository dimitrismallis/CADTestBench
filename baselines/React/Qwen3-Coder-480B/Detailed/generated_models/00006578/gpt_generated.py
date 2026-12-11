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
        length = 1.5
        width = 1.02857
        height = 0.17143
        hole_diameter = 0.095635
        inset_length = 0.263507
        inset_width = 0.219429
    
        # Create the rectangular prism
        prism = cq.Workplane("XY").box(length, width, height)
    
        # Calculate hole positions
        # Holes are inset from edges, so their coordinates relative to center are:
        x_pos = length/2 - inset_length
        y_pos = width/2 - inset_width
    
        # Select top face and create workplane
        top_face = prism.faces(">Z").workplane()
    
        # Create points for the four holes (relative to center)
        hole_points = [
            (x_pos, y_pos),    # Top-right
            (-x_pos, y_pos),   # Top-left
            (x_pos, -y_pos),   # Bottom-right
            (-x_pos, -y_pos)   # Bottom-left
        ]
    
        # Create the holes
        result = top_face.pushPoints(hole_points).hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00006578/gpt_generated.stl')
