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
        side = 20.0
        depth = 10.0
        half = side / 2.0
    
        # Draw the profile:
        # Start at bottom-left corner (-half, 0)
        # Go around the square bottom and sides, then arc across the top
        result = (
            cq.Workplane("XY")
            .moveTo(-half, 0)
            .lineTo(half, 0)          # bottom edge (left to right)
            .lineTo(half, side)       # right side (bottom to top)
            # Semicircle arc from (half, side) to (-half, side)
            # The arc goes upward, center at (0, side), radius = half
            .threePointArc((0, side + half), (-half, side))
            .lineTo(-half, 0)         # left side (top to bottom)
            .close()
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00984488/gpt_generated.stl')
