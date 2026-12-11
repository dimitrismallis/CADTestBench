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
        # Dimensions
        length = 1.08869    # X direction
        width = 0.870954    # Y direction
        height = 0.108869   # Z direction (extrusion)
        fillet_r = 0.217746 # fillet radius for top corners
    
        hole_diameter = 0.195965
        hole_radius = hole_diameter / 2
    
        # Position from left edge
        hole_x_from_left = 0.228625
    
        # In centered coordinates:
        half_l = length / 2
        half_w = width / 2
        r = fillet_r
    
        # Hole position in centered coordinates
        hole_x = -half_l + hole_x_from_left  # = -0.544345 + 0.228625 = -0.31572
        hole_y = half_w - r  # center of the fillet arc, "just below top edges"
    
        # Approach: Draw the 2D profile manually with arcs at top corners
        # Top-right arc: from (half_l, half_w - r) curving to (half_l - r, half_w)
        # Arc midpoint at 45 degrees from center (half_l - r, half_w - r):
        cos45 = math.cos(math.radians(45))
        sin45 = math.sin(math.radians(45))
    
        # Top-right arc midpoint
        tr_cx = half_l - r
        tr_cy = half_w - r
        tr_mid_x = tr_cx + r * cos45
        tr_mid_y = tr_cy + r * sin45
    
        # Top-left arc midpoint
        tl_cx = -half_l + r
        tl_cy = half_w - r
        tl_mid_x = tl_cx - r * cos45  # 135 degrees
        tl_mid_y = tl_cy + r * sin45
    
        # Build the profile
        tag_profile = (
            cq.Workplane("XY")
            .moveTo(-half_l, -half_w)          # bottom-left
            .lineTo(half_l, -half_w)           # bottom edge
            .lineTo(half_l, half_w - r)        # right edge up to arc start
            .threePointArc((tr_mid_x, tr_mid_y), (half_l - r, half_w))  # top-right arc
            .lineTo(-half_l + r, half_w)       # top edge
            .threePointArc((tl_mid_x, tl_mid_y), (-half_l, half_w - r))  # top-left arc
            .lineTo(-half_l, -half_w)          # left edge back down
            .close()
        )
    
        # Extrude the profile
        tag = tag_profile.extrude(height)
    
        # Add the circular cutout
        tag = (
            tag
            .faces(">Z")
            .workplane()
            .moveTo(hole_x, hole_y)
            .circle(hole_radius)
            .cutThruAll()
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670266/gpt_generated.stl')
