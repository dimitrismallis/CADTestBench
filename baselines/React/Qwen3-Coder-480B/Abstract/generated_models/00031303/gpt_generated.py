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
        rect_width = 20.0
        rect_height = 30.0
        extrude_height = 5.0
        hole_diameter = rect_width / 4.0  # 1/4 of the width
    
        # Create U-shaped profile using wire construction
        # Draw the outline of the U shape
        u_profile = (
            cq.Workplane("XY")
            .moveTo(-rect_width/2, -rect_height/2)  # Start at bottom left
            .lineTo(-rect_width/2, rect_height/2)   # Left side up
            .lineTo(rect_width/2, rect_height/2)    # Top side
            .lineTo(rect_width/2, -rect_height/2)   # Right side down
            .lineTo(rect_width/2, -rect_height/2 - rect_width/2)  # Down to start arc
            .threePointArc((0, -rect_height/2 - rect_width/2), (-rect_width/2, -rect_height/2))  # Semi-circle back
            .close()  # Close the wire
        )
    
        # Extrude the U-shape
        tag_3d = u_profile.extrude(extrude_height)
    
        # Create circular cutout at center of semi-circle
        # The center of semi-circle is at (0, -rect_height/2 - rect_width/4)
        result = (
            tag_3d
            .faces(">Z")  # Select top face to work on
            .workplane()
            .center(0, -rect_height/2 - rect_width/4)  # Move to center of semi-circle
            .hole(hole_diameter)  # Make hole through entire thickness
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00031303/gpt_generated.stl')
