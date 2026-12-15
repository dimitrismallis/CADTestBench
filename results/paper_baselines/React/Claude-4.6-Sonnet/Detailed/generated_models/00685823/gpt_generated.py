import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        length = 0.668421
        width = 0.334211
        height = 0.668421
        radius = 0.2625 / 2  # 0.13125
    
        # Corner of the cutout (top-right)
        cx = length
        cy = width
    
        # Arc start and end points (on the rectangle edges)
        arc_start = (cx - radius, cy)       # on top edge
        arc_end = (cx, cy - radius)         # on right edge
    
        # Midpoint of the arc (at 45 degrees from center, going inward)
        # The arc is a quarter circle centered at (cx, cy)
        # At 45 degrees: center + radius*(cos(225°), sin(225°)) relative to corner
        # Actually the arc curves inward, so midpoint is at 45° from corner going inward
        mid_angle = math.radians(225)  # pointing toward bottom-left from corner
        arc_mid = (cx + radius * math.cos(mid_angle), cy + radius * math.sin(mid_angle))
    
        # Build the profile as a closed wire
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(cx, 0)                          # bottom edge
            .lineTo(arc_end[0], arc_end[1])         # right edge up to arc start
            .threePointArc(arc_mid, arc_start)      # quarter circle arc (concave cut)
            .lineTo(0, cy)                          # top edge
            .close()                                # left edge back to start
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00685823/gpt_generated.stl')
