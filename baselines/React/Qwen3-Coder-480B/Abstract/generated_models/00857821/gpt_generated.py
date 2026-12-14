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
        # Create a heart shape using basic CADQuery operations
        # A heart can be made with two circles and a triangle-like shape at the bottom
    
        # Create the heart using a combination of circles and a V-shape
        heart = (
            cq.Workplane("XY")
            # Create the two circles for the top lobes
            .moveTo(-3, 7).circle(5).extrude(5)
            .moveTo(3, 7).circle(5).extrude(5)
            # Create the bottom part with a rotated square/lozenge
            .moveTo(0, 0)
            .polyline([(-3, 7), (0, -3), (3, 7), (-3, 7)])  # Triangle pointing down
            .close()
            .extrude(5)
            # Union all parts together
            .union(
                cq.Workplane("XY")
                .moveTo(-3, 7).circle(5).extrude(5)
            )
            .union(
                cq.Workplane("XY")
                .moveTo(3, 7).circle(5).extrude(5)
            )
        )
    
        # Simplify the approach - create a single 2D heart shape and extrude
        heart = (
            cq.Workplane("XY")
            # Draw a simplified heart shape
            .moveTo(0, 0)
            .lineTo(-3, 3)      # Left side slope
            .threePointArc((-3, 6), (0, 9))  # Left curve
            .threePointArc((3, 6), (3, 3))   # Right curve
            .lineTo(0, 0)       # Back to bottom point
            .close()
            .extrude(5)
        )
    
        return heart
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00857821/gpt_generated.stl')
