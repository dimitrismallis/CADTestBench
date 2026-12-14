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
        # Parameters
        rect_length = 0.75
        rect_width = 0.75
        extrude_height = 0.16071
        semicircle_diameter = 0.75
        hole_diameter = 0.267857
    
        # Create the U-shaped tag by first creating a 2D profile
        # Start with a rectangle
        tag_profile = cq.Workplane("XY")
    
        # Create rectangle centered at origin
        # Then add a semicircle at the bottom
        # Rectangle goes from -0.375 to +0.375 in X, and 0 to 0.75 in Y (if we place bottom at Y=0)
        # Semicircle is centered at (0, 0) with radius 0.375
    
        # Method: Create a rectangle and a semicircle separately, then combine
        # Rectangle from (0,0) to (0.75, 0.75) - but we want it centered
        # Let's center it: from (-0.375, 0) to (0.375, 0.75)
    
        # Better approach: Draw the U shape as a single 2D profile
        tag_profile = (
            cq.Workplane("XY")
            .moveTo(-rect_length/2, 0)  # Bottom left of rectangle
            .lineTo(-rect_length/2, rect_width)  # Left side
            .lineTo(rect_length/2, rect_width)   # Top side
            .lineTo(rect_length/2, 0)    # Right side down to bottom
            # Now add the semicircle at the bottom
            .threePointArc((0, -semicircle_diameter/2), (-rect_length/2, 0))  # Semicircle connecting back to start
            .close()
        )
    
        # Extrude the profile
        result = tag_profile.extrude(extrude_height)
    
        # Create the hole at the center of the semicircle (at origin, since semicircle is centered at origin)
        hole = cq.Workplane("XY").circle(hole_diameter/2).extrude(extrude_height)
        result = result.cut(hole)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00031303/gpt_generated.stl')
