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
        length = 80.0   # longer dimension (X)
        width  = 40.0   # shorter dimension (Y)
        height = 20.0   # extrusion height (Z)
    
        # Step 1: Create the rectangular box
        box = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Step 2: Draw a semi-circle on the top face
        # The flat edge of the semi-circle lies on the longer side (length direction, X-axis)
        # The semi-circle is centered at the origin of the top face
        # Flat edge along X-axis (at y = -width/2, the bottom longer edge)
        # Semi-circle radius = width/2 = 20mm, extending inward (upward in Y)
    
        radius = width / 2  # 20mm
    
        # Draw the semi-circle profile on the top face
        # Flat edge at y = -radius (bottom of the semi-circle), arc going up to y = +radius
        # We'll place the flat edge along the longer side (X direction)
        # The semi-circle center is at (0, -radius) relative to workplane origin
        # Actually, let's center the semi-circle at the midpoint of the longer side
        # Flat edge: from (-radius, 0) to (radius, 0), arc going into +Y direction
    
        result = (
            box
            .faces(">Z")
            .workplane()
            .moveTo(0, -radius)          # center of the flat edge
            .line(radius, 0)             # go right to (radius, -radius) -- wait, let me reconsider
        )
    
        # Let me redo the semi-circle sketch more carefully
        # Semi-circle with flat edge along X-axis (the longer dimension)
        # Flat edge from (-radius, 0) to (radius, 0)
        # Arc from (radius, 0) through (0, radius) to (-radius, 0) -- upper half
        # This semi-circle is centered at origin of the top face
    
        # Using moveTo and arc operations:
        result = (
            box
            .faces(">Z")
            .workplane()
            .moveTo(-radius, 0)
            .lineTo(radius, 0)
            .threePointArc((0, radius), (-radius, 0))
            .close()
            .cutBlind(-height)  # cut downward through the full height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00995759/gpt_generated.stl')
