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
        # Step 1: Create the first cylinder (diameter 1.5, height 0.06)
        cylinder1 = cq.Workplane("XY").circle(1.5/2).extrude(0.06)
    
        # Step 3: Cut the rectangle from the first cylinder BEFORE adding the second cylinder
        # Positioning calculations:
        # First cylinder radius = 0.75
        # Padding from edge = 0.12
        # Rectangle length = 0.21
        # Rectangle should start at x = 0.75 - 0.12 = 0.63
        # Rectangle center x = 0.63 + 0.21/2 = 0.735
    
        rectangle_x_center = 0.75 - 0.12 + 0.21/2  # = 0.735
    
        # Create rectangle cutter (centered at calculated position)
        cutter = (
            cq.Workplane("XY")
            .center(rectangle_x_center, 0)  # Move to correct X position, Y=0 (centered)
            .rect(0.21, 0.45)
            .extrude(0.06)  # Same height as first cylinder
        )
    
        # Cut the rectangle from the first cylinder
        cylinder1_cut = cylinder1.cut(cutter)
    
        # Step 2: Create the second cylinder (diameter 0.75, height 0.375) in the middle
        cylinder2 = cq.Workplane("XY").circle(0.75/2).extrude(0.375)
    
        # Combine the cut first cylinder with the second cylinder
        result = cylinder1_cut.union(cylinder2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520671/gpt_generated.stl')
