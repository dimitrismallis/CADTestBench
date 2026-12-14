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
        # Create a ring by making an annular 2D shape and extruding along Y-axis
        outer_radius = 10
        inner_radius = 5
        extrude_length = 20
    
        # Create a ring (annulus) in the XZ plane and extrude along Y-axis
        ring = (
            cq.Workplane("XZ")
            .circle(outer_radius)      # Outer circle
            .circle(inner_radius)      # Inner circle (cutting hole)
            .extrude(extrude_length)   # Extrude along Y-axis
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670279/gpt_generated.stl')
