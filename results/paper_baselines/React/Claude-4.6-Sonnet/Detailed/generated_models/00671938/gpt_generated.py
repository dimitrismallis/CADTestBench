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
        height = 0.75
        diameter = 0.419231
        radius = diameter / 2  # 0.2096155
    
        # First cylinder centered at (-0.09259, -0.022198)
        x1, y1 = -0.09259, -0.022198
        # Second cylinder centered at (0.082574, 0.01872)
        x2, y2 = 0.082574, 0.01872
    
        # Create the first cylinder
        cyl1 = (
            cq.Workplane("XY")
            .moveTo(x1, y1)
            .circle(radius)
            .extrude(height)
        )
    
        # Create the second cylinder
        cyl2 = (
            cq.Workplane("XY")
            .moveTo(x2, y2)
            .circle(radius)
            .extrude(height)
        )
    
        # Union the two cylinders
        result = cyl1.union(cyl2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00671938/gpt_generated.stl')
