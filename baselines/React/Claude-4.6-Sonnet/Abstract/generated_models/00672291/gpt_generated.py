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
        # Parameters for the L-shaped bracket
        long_leg_length = 100.0   # Length of the long vertical part of the L
        short_leg_length = 60.0   # Length of the horizontal part of the L
        thickness = 10.0          # Thickness of the bracket arms
        extrude_depth = 20.0      # Depth (extrusion length)
    
        # Draw the L-shaped profile on the XY plane
        # Starting from bottom-left corner, going clockwise
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(short_leg_length, 0)          # Bottom edge (horizontal leg)
            .lineTo(short_leg_length, thickness)  # Right side of horizontal leg
            .lineTo(thickness, thickness)         # Inner corner step
            .lineTo(thickness, long_leg_length)   # Right side of vertical leg
            .lineTo(0, long_leg_length)           # Top edge of vertical leg
            .close()                              # Back to start (left side)
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00672291/gpt_generated.stl')
