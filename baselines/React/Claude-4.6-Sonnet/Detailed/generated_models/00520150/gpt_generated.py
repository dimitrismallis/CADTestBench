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
        # L-shape dimensions
        total_length = 0.75   # along X
        total_width = 0.75    # along Y
        height = 0.1875       # extrusion height (Z)
    
        # Arm thickness (half of total dimension)
        arm_thickness = total_length / 2  # 0.375
    
        # Define the L-shape profile as a closed polygon
        # Starting from bottom-left, going clockwise:
        # The L-shape occupies the full 0.75 x 0.75 bounding box
        # with a rectangular cutout in the top-right corner
    
        # Points of the L-shape (in XY plane):
        # Bottom-left -> Bottom-right -> Up to arm_thickness -> 
        # Left to arm_thickness -> Up to top -> Left to 0 -> Close
    
        points = [
            (0, 0),                          # bottom-left
            (total_length, 0),               # bottom-right
            (total_length, arm_thickness),   # right side up to arm height
            (arm_thickness, arm_thickness),  # inner corner
            (arm_thickness, total_width),    # up to top of vertical arm
            (0, total_width),                # top-left
        ]
    
        # Create the L-shape using the Workplane API
        result = (
            cq.Workplane("XY")
            .moveTo(points[0][0], points[0][1])
            .lineTo(points[1][0], points[1][1])
            .lineTo(points[2][0], points[2][1])
            .lineTo(points[3][0], points[3][1])
            .lineTo(points[4][0], points[4][1])
            .lineTo(points[5][0], points[5][1])
            .close()
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520150/gpt_generated.stl')
