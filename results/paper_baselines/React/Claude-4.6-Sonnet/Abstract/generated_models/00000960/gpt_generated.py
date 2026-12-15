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
        # First rectangle (larger box)
        # Dimensions: 40 (X) x 20 (Y) x 30 (Z), centered at origin
        box1_length = 40
        box1_width = 20
        box1_height = 30
    
        # Second rectangle (smaller box)
        # Dimensions: 20 (X) x 20 (Y) x 20 (Z)
        # Connects to the right edge of box1 (at x = box1_length/2 = 20)
        # Starts halfway up box1 (at z = 0, since box1 is centered and half height = 15)
        box2_length = 20
        box2_width = 20
        box2_height = 20
    
        # Create first box centered at origin
        box1 = cq.Workplane("XY").box(box1_length, box1_width, box1_height)
    
        # The right edge of box1 is at x = box1_length/2 = 20
        # The second box should start at x = 20 (right edge of box1)
        # and extend to x = 20 + box2_length = 40
        # So the center of box2 in X is at x = 20 + box2_length/2 = 30
    
        # "Starting halfway up" means bottom of box2 is at z = 0 (midpoint of box1)
        # box2 goes from z=0 to z=box2_height=20
        # Center of box2 in Z is at z = box2_height/2 = 10
    
        box2_center_x = box1_length / 2 + box2_length / 2  # = 30
        box2_center_y = 0  # same Y center
        box2_center_z = box2_height / 2  # = 10 (starts at z=0, goes to z=20)
    
        box2 = (
            cq.Workplane("XY")
            .center(box2_center_x, box2_center_y)
            .box(box2_length, box2_width, box2_height, centered=(True, True, False))
        )
    
        # Combine both boxes into a single compound
        result = box1.union(box2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00000960/gpt_generated.stl')
