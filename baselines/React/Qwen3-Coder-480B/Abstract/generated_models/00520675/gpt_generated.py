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
        outer_radius = 50
        inner_radius = 30
        height = 20
    
        # Create sketch for annulus
        s = cq.Sketch()
        s = s.circle(outer_radius)  # Outer circle
        s = s.circle(inner_radius, mode='s')  # Inner circle (subtractive)
    
        # Extrude the annulus to create a ring
        ring = cq.Workplane("XY").placeSketch(s).extrude(height)
    
        # Create a solid disk at the bottom to close it (same outer radius)
        bottom_cap = cq.Workplane("XY").circle(outer_radius).extrude(2)
    
        # Union the ring and bottom cap to create a closed vessel
        result = ring.union(bottom_cap)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520675/gpt_generated.stl')
