import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        W = 40.0        # width of rectangle
        H = 60.0        # height of rectangle
        R = W / 2       # radius of semi-circle = 20mm
        thickness = 5.0 # extrusion thickness
        hole_r = R / 4  # hole radius = 1/4 of semi-circle diameter / 2 = R/4 = 5mm
    
        # Build the tag profile as a closed wire on XY plane
        # Rectangle top, semi-circle at bottom extending in -Y direction
        # Points:
        #   Bottom-left of rectangle: (-R, 0)
        #   Top-left: (-R, H)
        #   Top-right: (R, H)
        #   Bottom-right: (R, 0)
        #   Arc through (0, -R) back to (-R, 0)
    
        tag_profile = (
            cq.Workplane("XY")
            .moveTo(-R, 0)
            .lineTo(-R, H)
            .lineTo(R, H)
            .lineTo(R, 0)
            .threePointArc((0, -R), (-R, 0))
            .close()
        )
    
        # Extrude the profile
        tag = tag_profile.extrude(thickness)
    
        # Add circular hole at center of semi-circle
        # Center of semi-circle is at (0, 0) on the XY plane
        # The hole goes through the full thickness
        tag = (
            tag
            .faces(">Z")
            .workplane()
            .moveTo(0, 0)
            .circle(hole_r)
            .cutThruAll()
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00031303/gpt_generated.stl')
