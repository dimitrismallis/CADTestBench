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
        horiz_length = 0.024896   # horizontal section length
        vert_length = 0.752339    # vertical section length
        thickness = 0.024896      # thickness of the L arms (using horiz as thickness)
        extrude_depth = 0.018672  # extrusion depth
    
        # L-shape profile:
        # The L has:
        #   - A vertical section (tall, slightly curved on one side)
        #   - A horizontal section (short, at the bottom)
        #
        # Let's define the L profile vertices going counterclockwise:
        # The L shape:
        #   - Bottom-left corner at origin (0, 0)
        #   - Bottom-right of horizontal section: (horiz_length + thickness, 0)  
        #   - Top-right of horizontal section: (horiz_length + thickness, thickness)
        #   - Inner corner: (thickness, thickness)
        #   - Top of vertical section: (thickness, vert_length)
        #   - Top-left: (0, vert_length)
        #   - Back to origin
    
        # The vertical section's right side (from (thickness, thickness) to (thickness, vert_length))
        # should be slightly curved using a spline
    
        # Let me use a simpler approach:
        # thickness = horiz_length (the horizontal section length IS the thickness)
        # The horizontal section extends further to the right
    
        t = thickness  # ~0.024896
        h = horiz_length  # ~0.024896 - this is the extra horizontal extension
        v = vert_length   # ~0.752339
    
        # Actually, re-reading: horizontal section length is 0.024896, vertical is 0.752339
        # The horizontal is "significantly smaller" than vertical - confirmed
        # Let me make the L where:
        #   - The vertical arm is v tall and t wide
        #   - The horizontal arm extends h to the right from the bottom of the vertical arm
        #   - The horizontal arm is t tall (same thickness)
    
        # Points of the L (going around):
        # P0 = (0, 0) - bottom left
        # P1 = (t + h, 0) - bottom right (horizontal arm end)
        # P2 = (t + h, t) - top right of horizontal arm
        # P3 = (t, t) - inner corner
        # P4 = (t, v) - top right of vertical arm (with curve)
        # P5 = (0, v) - top left
        # back to P0
    
        # The vertical section right side from P3 to P4 is slightly curved
        # Use a spline with a slight bulge
    
        # Spline control points for the right side of vertical arm
        # from (t, t) to (t, v) with slight curve
        mid_y = (t + v) / 2
        bulge = t * 0.3  # slight curve amount
    
        # Create the profile using wire building
        p0 = (0, 0)
        p1 = (t + h, 0)
        p2 = (t + h, t)
        p3 = (t, t)
        p4 = (t, v)
        p5 = (0, v)
    
        # Spline intermediate point for the curve on right side of vertical section
        p3_mid = (t + bulge, mid_y)  # slight outward bulge
    
        result = (
            cq.Workplane("XY")
            .moveTo(p0[0], p0[1])
            .lineTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .spline(
                [(p3_mid[0], p3_mid[1]), (p4[0], p4[1])],
                includeCurrent=True
            )
            .lineTo(p5[0], p5[1])
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00995733/gpt_generated.stl')
