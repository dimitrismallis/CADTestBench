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
        # Wrench parameters
        length = 0.848067
        width = 0.197368
    
        # Circle radii at each end
        r_small = 0.157782 / 2  # 0.078891
        r_large = 0.196626 / 2  # 0.098313
    
        # Hole diameters
        hole_d = 0.094737
    
        # Centers of the two end circles
        # Place them along X axis, centered at origin
        x_small = -length / 2  # left end
        x_large = length / 2   # right end
    
        # Distance between centers
        d = length  # 0.848067
    
        # Compute external tangent lines between the two circles
        # For external tangents: sin(alpha) = (r_large - r_small) / d
        # (since r_large > r_small, the tangent lines are not parallel)
        alpha = math.asin((r_large - r_small) / d)
    
        # The tangent points on each circle:
        # For the top tangent line:
        # On small circle (left): angle = pi/2 + alpha (measured from positive x)
        # On large circle (right): angle = pi/2 + alpha
    
        # Top tangent:
        # Point on small circle: center + r_small * (cos(pi/2 + alpha), sin(pi/2 + alpha))
        # Point on large circle: center + r_large * (cos(pi/2 + alpha), sin(pi/2 + alpha))
    
        angle_top = math.pi / 2 + alpha
        angle_bot = -math.pi / 2 - alpha  # or -(pi/2 + alpha)
    
        # Tangent points on small circle (left)
        tx_small_top = x_small + r_small * math.cos(angle_top)
        ty_small_top = r_small * math.sin(angle_top)
    
        tx_small_bot = x_small + r_small * math.cos(angle_bot)
        ty_small_bot = r_small * math.sin(angle_bot)
    
        # Tangent points on large circle (right)
        tx_large_top = x_large + r_large * math.cos(angle_top)
        ty_large_top = r_large * math.sin(angle_top)
    
        tx_large_bot = x_large + r_large * math.cos(angle_bot)
        ty_large_bot = r_large * math.sin(angle_bot)
    
        # Build the profile as a closed wire
        # Start at top tangent point on small circle
        # Go: arc around small circle (left side, top to bottom going counterclockwise on left)
        # Then line to bottom tangent point on large circle
        # Then arc around large circle (right side, bottom to top going counterclockwise)
        # Then line back to start
    
        # The arc on the small circle goes from top tangent point to bottom tangent point
        # going around the LEFT side (the far left of the small circle)
        # Arc midpoint on small circle: leftmost point = (x_small - r_small, 0)
    
        mid_small_x = x_small - r_small
        mid_small_y = 0.0
    
        # The arc on the large circle goes from bottom tangent point to top tangent point
        # going around the RIGHT side (the far right of the large circle)
        mid_large_x = x_large + r_large
        mid_large_y = 0.0
    
        # Extrusion thickness
        thickness = 0.05  # reasonable thickness for a wrench
    
        # Build the 2D profile using CadQuery wire operations
        profile = (
            cq.Workplane("XY")
            .moveTo(tx_small_top, ty_small_top)
            .threePointArc((mid_small_x, mid_small_y), (tx_small_bot, ty_small_bot))
            .lineTo(tx_large_bot, ty_large_bot)
            .threePointArc((mid_large_x, mid_large_y), (tx_large_top, ty_large_top))
            .close()
        )
    
        # Extrude the profile
        wrench = profile.extrude(thickness)
    
        # Add holes at the centers of each circle
        # Hole in small circle end
        wrench = (
            wrench
            .faces(">Z")
            .workplane()
            .moveTo(x_small, 0)
            .circle(hole_d / 2)
            .cutThruAll()
        )
    
        # Hole in large circle end
        wrench = (
            wrench
            .faces(">Z")
            .workplane()
            .moveTo(x_large, 0)
            .circle(hole_d / 2)
            .cutThruAll()
        )
    
        return wrench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997229/gpt_generated.stl')
