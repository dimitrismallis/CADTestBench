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
        # Create an obtuse scalene triangle using the Sketch API
        # Vertices: (0,0), (4,0), (1,1)
        # This creates a scalene triangle (all sides different lengths)
        # And it's obtuse because the angle at (1,1) is greater than 90 degrees
        # (dot product of vectors from (1,1) to other points is negative)
    
        triangle = (
            cq.Sketch()
            .segment((0, 0), (4, 0))  # Base of triangle
            .segment((4, 0), (1, 1))  # Right side
            .segment((1, 1), (0, 0))  # Left side
            .assemble()
        )
    
        # Place the sketch on the XY workplane and extrude slightly to make it visible in 3D
        result = cq.Workplane("XY").placeSketch(triangle).extrude(1)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00005721/gpt_generated.stl')
