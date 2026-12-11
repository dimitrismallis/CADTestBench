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
        rect_width = 90
        rect_height = 60  # 2/3 of width
        cutout_size = 30  # 1/3 of rectangle size
        extrude_height = 10
    
        # Create the base rectangle and extrude it
        base = cq.Workplane("XY").rect(rect_width, rect_height).extrude(extrude_height)
    
        # Calculate position for the cutout
        # Rectangle spans from y = -30 to y = 30
        # Center of top edge is at y = 30
        # Square cutout of size 30 should have its top at y = 30
        # So square center should be at y = 30 - 15 = 15
        cutout_y_center = 15
    
        # Select top face, create workplane, draw cutout, and cut through all
        result = (base
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .center(0, cutout_y_center)  # Move to position of cutout center
                  .rect(cutout_size, cutout_size)  # Draw the square cutout
                  .cutThruAll())  # Cut through the entire solid
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00681999/gpt_generated.stl')
