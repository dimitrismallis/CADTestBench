import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        length = 1.48234    # X direction
        width = 0.413495    # Y direction
        height = 0.039009   # Z direction
    
        # Right cutout dimensions
        rc_len = 0.147465   # X extent
        rc_wid = 0.183609   # Y extent
        rc_offset = 0.115044  # distance from right edge (gap before cutout)
    
        # Left cutout dimensions
        lc_len = 0.320737   # X extent
        lc_wid = 0.187173   # Y extent
        lc_offset = 0.101171  # distance from left edge (gap before cutout)
    
        # Translation
        tx = 0.008832
        tz = height / 2.0
    
        # Half dimensions
        half_l = length / 2.0
        half_w = width / 2.0
    
        # Right cutout: notch cut from right edge, centered in Y
        # The cutout is offset rc_offset from the right edge
        # So the cutout occupies x from (half_l - rc_offset - rc_len) to (half_l - rc_offset)
        rc_x_right = half_l - rc_offset        # inner boundary (right side of notch)
        rc_x_left  = rc_x_right - rc_len       # outer boundary (left side of notch)
        rc_y_top   =  rc_wid / 2.0
        rc_y_bot   = -rc_wid / 2.0
    
        # Left cutout: notch cut from left edge, centered in Y
        # The cutout is offset lc_offset from the left edge
        lc_x_left  = -half_l + lc_offset       # inner boundary (left side of notch)
        lc_x_right = lc_x_left + lc_len        # outer boundary (right side of notch)
        lc_y_top   =  lc_wid / 2.0
        lc_y_bot   = -lc_wid / 2.0
    
        # Trace the 2D profile counter-clockwise starting from bottom-left corner
        # The profile includes notches on left and right edges
        profile_pts = [
            # Bottom-left corner
            (-half_l, -half_w),
            # Bottom edge going right
            ( half_l, -half_w),
            # Right edge going up - encounter right cutout notch
            ( half_l,  rc_y_bot),
            ( rc_x_right, rc_y_bot),
            ( rc_x_right, rc_y_top),
            ( half_l,  rc_y_top),
            # Continue up right edge to top-right corner
            ( half_l,  half_w),
            # Top edge going left
            (-half_l,  half_w),
            # Left edge going down - encounter left cutout notch
            (-half_l,  lc_y_top),
            ( lc_x_left, lc_y_top),
            ( lc_x_left, lc_y_bot),
            (-half_l,  lc_y_bot),
            # Continue down left edge back to start
            (-half_l, -half_w),
        ]
    
        # Build the profile using lineTo
        wp = cq.Workplane("XY")
        wire = wp.moveTo(profile_pts[0][0], profile_pts[0][1])
        for pt in profile_pts[1:]:
            wire = wire.lineTo(pt[0], pt[1])
        wire = wire.close()
    
        # Extrude to height
        result = wire.extrude(height)
    
        # Translate: X by tx, Z by tz (center vertically)
        result = result.translate((tx, 0, tz))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00999126/gpt_generated.stl')
