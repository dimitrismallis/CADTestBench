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
        # Create a sketch of an isosceles triangle with base angles close to 90 degrees
        # Let's make a triangle with base 10 units and height 10 units
        # This will have base angles of 45 degrees (since tan(45) = 1)
        # But the prompt says "close to 90 degrees", so let me re-read...
        # Actually, if two angles are close to 90 degrees, and we're talking about a triangle,
        # the sum of angles in a triangle is 180 degrees, so if two angles are close to 90,
        # their sum would be close to 180, leaving little for the third angle.
        # This seems like it might be misinterpreted. Let me assume they mean
        # an isosceles triangle where the two equal angles are close to 90 degrees.
        # That's impossible since then the third angle would be close to 0.
        # Perhaps they mean the triangle has a very sharp apex angle?
        # Let me interpret this as a tall isosceles triangle with small base angles.
    
        # Let's define a triangle with:
        # Base = 2 units
        # Height = 10 units
        # This gives us base angles of arctan(10/1) = arctan(10) ≈ 84.3 degrees
        # Which is close to 90 degrees
    
        base_length = 2.0
        height = 10.0
    
        # Define the three vertices of the isosceles triangle
        # Base vertices at (-1, 0) and (1, 0)
        # Apex at (0, 10)
        points = [
            (-base_length/2, 0),
            (base_length/2, 0),
            (0, height)
        ]
    
        # Create the triangle using the Sketch API
        sketch = (
            cq.Sketch()
            .segment(points[0], points[1])  # Base
            .segment(points[1], points[2])  # Right side
            .segment(points[2], points[0])  # Left side
            .assemble()
        )
    
        # Extrude the triangle to create a 3D object
        result = cq.Workplane("XY").placeSketch(sketch).extrude(5.0)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670466/gpt_generated.stl')
