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
        # Define triangle parameters
        base_length = 1.5
        height = 0.73113
        extrude_depth = 0.00472
    
        # Create vertices for an obtuse scalene triangle
        # Place base centered on X-axis from (-base_length/2, 0) to (base_length/2, 0)
        # Place apex at (0.8, height) to make angle at right vertex obtuse and scalene
    
        # Define vertices
        v1 = (-base_length/2, 0)      # Left base vertex
        v2 = (base_length/2, 0)       # Right base vertex  
        v3 = (0.8, height)            # Apex vertex (positioned to make obtuse angle at right vertex)
    
        # Create the triangle using Sketch API
        sketch = (
            cq.Sketch()
            .segment(v1, v2)  # Base
            .segment(v2, v3)  # Right side
            .segment(v3, v1)  # Left side
            .assemble()       # Close the triangle
        )
    
        # Extrude the triangle
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00005721/gpt_generated.stl')
