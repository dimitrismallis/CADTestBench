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
        # Define the side profile of the three-step pedestal
        # Steps are symmetric, drawn on the XZ plane
        # Step 1 (base): width=60, height=10
        # Step 2 (middle): width=40, height=10
        # Step 3 (top): width=20, height=10
        # Depth (extrusion in Y): 60
    
        depth = 60  # extrusion depth
    
        # Profile points (X, Z) for the staircase shape
        # Drawn as a closed polygon on the XZ plane
        profile_points = [
            (-30,  0),   # bottom-left of base
            ( 30,  0),   # bottom-right of base
            ( 30, 10),   # top-right of base
            ( 20, 10),   # step in to level 2 (right)
            ( 20, 20),   # top-right of step 2
            ( 10, 20),   # step in to level 3 (right)
            ( 10, 30),   # top-right of step 3
            (-10, 30),   # top-left of step 3
            (-10, 20),   # step out from level 3 (left)
            (-20, 20),   # top-left of step 2
            (-20, 10),   # step out from level 2 (left)
            (-30, 10),   # top-left of base
        ]
    
        # Build the profile on the XZ plane (normal = Y axis)
        # We'll use the XZ plane and extrude in Y direction
        result = (
            cq.Workplane("XZ")
            .moveTo(profile_points[0][0], profile_points[0][1])
            .lineTo(profile_points[1][0], profile_points[1][1])
            .lineTo(profile_points[2][0], profile_points[2][1])
            .lineTo(profile_points[3][0], profile_points[3][1])
            .lineTo(profile_points[4][0], profile_points[4][1])
            .lineTo(profile_points[5][0], profile_points[5][1])
            .lineTo(profile_points[6][0], profile_points[6][1])
            .lineTo(profile_points[7][0], profile_points[7][1])
            .lineTo(profile_points[8][0], profile_points[8][1])
            .lineTo(profile_points[9][0], profile_points[9][1])
            .lineTo(profile_points[10][0], profile_points[10][1])
            .lineTo(profile_points[11][0], profile_points[11][1])
            .close()
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00682075/gpt_generated.stl')
