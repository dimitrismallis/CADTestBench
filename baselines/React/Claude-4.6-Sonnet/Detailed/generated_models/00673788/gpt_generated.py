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
        # Create the base square extruded to height
        length = 1.5
        width = 1.5
        height = 0.09375
    
        base = cq.Workplane("XY").box(length, width, height)
    
        # Square spans from -0.75 to 0.75 in X and Y (centered)
        # Bottom-right corner is at (0.75, -0.75)
        # Triangle right angle at bottom-right corner
        # One leg along bottom edge (Y = -0.75): 1.125 units going left
        #   → from (0.75, -0.75) to (0.75 - 1.125, -0.75) = (-0.375, -0.75)
        # Other leg along right edge (X = 0.75): 1.3125 units going up
        #   → from (0.75, -0.75) to (0.75, -0.75 + 1.3125) = (0.75, 0.5625)
    
        # Triangle vertices (in 2D on XY plane):
        p1 = (0.75, -0.75)    # right angle corner (bottom-right)
        p2 = (-0.375, -0.75)  # along bottom edge
        p3 = (0.75, 0.5625)   # along right edge
    
        # Create the triangle as a cutting tool
        # Use a workplane below the base to ensure full cut
        triangle_cut = (
            cq.Workplane(cq.Plane(origin=(0, 0, -height), xDir=(1,0,0), normal=(0,0,1)))
            .moveTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .close()
            .extrude(height * 3)  # extrude enough to cut through entire base
        )
    
        # Cut the triangle from the base
        result = base.cut(triangle_cut)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00673788/gpt_generated.stl')
