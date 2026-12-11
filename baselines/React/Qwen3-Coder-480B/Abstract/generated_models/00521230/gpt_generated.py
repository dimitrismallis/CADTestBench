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
        # Define parameters
        cylinder_radius = 5
        cylinder_height = 50
        hole_diameter = 9.5  # Slightly smaller than cylinder diameter (10mm)
    
        # Create the long, thin cylinder
        result = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Create hole near the top (5mm from top)
        result = (
            result
            .faces(">Z")
            .workplane(offset=-5)  # 5mm from the top face
            .hole(hole_diameter)
        )
    
        # Create first hole near the bottom at center (5mm from bottom)
        result = (
            result
            .faces("<Z")
            .workplane(offset=5)  # 5mm from the bottom face
            .hole(hole_diameter)
        )
    
        # Create second hole near the bottom but offset from center
        # This will be "closer to the cylinder's center" compared to being at the edge
        result = (
            result
            .faces("<Z")
            .workplane(offset=5)  # 5mm from the bottom face
            .center(2, 0)  # Offset 2mm in X direction from center
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00521230/gpt_generated.stl')
