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
        length = 0.75          # Y dimension
        width = 0.375          # X dimension
        height = 0.015611
        hole_diameter = 0.09375
        padding = 0.015625
    
        # Create the rectangular box (note: box takes xLen, yLen, zLen)
        result = cq.Workplane("XY").box(width, length, height)
    
        # Calculate hole position (relative to center)
        # Box is centered, so:
        # X range is [-width/2, width/2] = [-0.1875, 0.1875]
        # Y range is [-length/2, length/2] = [-0.375, 0.375]
        # Hole should be padding distance from right and top edges:
        hole_x = (width / 2) - padding   # 0.1875 - 0.015625 = 0.171875
        hole_y = (length / 2) - padding  # 0.375 - 0.015625 = 0.359375
    
        # Add the hole by selecting the top face, creating a workplane, moving to position, and drilling
        result = result.faces(">Z").workplane().center(hole_x, hole_y).hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00672352/gpt_generated.stl')
