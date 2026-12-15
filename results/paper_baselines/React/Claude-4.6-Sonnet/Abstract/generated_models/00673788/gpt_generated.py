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
        side = 100       # square side length
        thickness = 5    # extrusion thickness
        tri_leg = 60     # length of each leg of the right triangle
    
        # Create the square plate (centered at origin)
        plate = cq.Workplane("XY").rect(side, side).extrude(thickness)
    
        # The square goes from -50 to +50 in X and Y
        # Bottom-right corner is at (50, -50)
        # Right triangle with right angle at (50, -50)
        # One leg goes left along the bottom edge: from (50, -50) to (50 - tri_leg, -50)
        # Other leg goes up along the right edge: from (50, -50) to (50, -50 + tri_leg)
        # Hypotenuse connects (50 - tri_leg, -50) to (50, -50 + tri_leg)
    
        half = side / 2  # 50
    
        # Triangle vertices (right angle at bottom-right corner)
        p1 = (half, -half)                    # right angle vertex (bottom-right)
        p2 = (half - tri_leg, -half)          # along bottom edge
        p3 = (half, -half + tri_leg)          # along right edge
    
        # Create the triangular cutout as an extruded profile
        triangle_cut = (
            cq.Workplane("XY")
            .moveTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .close()
            .extrude(thickness)
        )
    
        # Cut the triangle from the plate
        result = plate.cut(triangle_cut)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00673788/gpt_generated.stl')
