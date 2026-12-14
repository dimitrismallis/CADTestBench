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
        width = 6
        length = 5 * width  # 30
        height = 3  # arbitrary height for the extrusion
        cylinder_radius = width / 3  # 2
        cylinder_height = height * 1.5  # Make cylinder taller than base
    
        # Create the rectangular base
        base = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Position cylinder on top of the rectangle, along one length edge and close to the end
        # Place it on the top face, near the positive X edge and positive Y edge
        small_offset = cylinder_radius * 0.1  # Very close to the edge
    
        cylinder = (
            cq.Workplane("XY")
            .workplane(offset=height)  # On top of the base
            .center((length/2) - small_offset, (width/2) - small_offset)  # Near the corner
            .circle(cylinder_radius)
            .extrude(cylinder_height)
        )
    
        # Combine the base and cylinder
        result = base.union(cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00009998/gpt_generated.stl')
