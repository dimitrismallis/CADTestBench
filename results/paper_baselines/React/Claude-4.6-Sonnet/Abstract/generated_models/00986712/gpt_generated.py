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
        length = 80.0    # long dimension
        width = 40.0     # short dimension
        height = 10.0    # extrusion height
        radius = 8.0     # corner rounding radius
        hole_d = 5.0     # hole diameter
        hole_offset_x = 12.0   # distance from the end along length
        hole_offset_y = 8.0    # distance from the rounded edge inward
    
        half_l = length / 2.0
        half_w = width / 2.0
    
        # Draw the profile with two rounded corners on the top long edge (+Y side)
        # Going counterclockwise:
        # bottom-left -> bottom-right -> right side up -> top-right arc -> top edge -> top-left arc -> left side down -> close
        profile = (
            cq.Workplane("XY")
            .moveTo(-half_l, -half_w)                          # start: bottom-left (sharp corner)
            .lineTo(half_l, -half_w)                           # bottom edge
            .lineTo(half_l, half_w - radius)                   # right side up to arc tangent point
            .radiusArc((half_l - radius, half_w), radius)      # top-right rounded corner
            .lineTo(-half_l + radius, half_w)                  # top edge
            .radiusArc((-half_l, half_w - radius), radius)     # top-left rounded corner
            .lineTo(-half_l, -half_w)                          # left side down
            .close()
            .extrude(height)
        )
    
        # Add two holes near the rounded corners on the top face
        hole_x1 = -half_l + hole_offset_x
        hole_x2 =  half_l - hole_offset_x
        hole_y   =  half_w - hole_offset_y  # inset from the rounded edge
    
        result = (
            profile
            .faces(">Z")
            .workplane()
            .pushPoints([(hole_x1, hole_y), (hole_x2, hole_y)])
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00986712/gpt_generated.stl')
