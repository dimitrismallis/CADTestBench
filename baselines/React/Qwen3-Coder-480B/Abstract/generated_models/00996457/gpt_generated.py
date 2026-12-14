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
        # Create the base sketch with two overlapping circles using Sketch API
        base_sketch = (
            cq.Sketch()
            .circle(10)
            .moved(locs=[cq.Location(cq.Vector(0, 0, 0))])
            .circle(10)
            .moved(locs=[cq.Location(cq.Vector(8, 0, 0))])
            .assemble()  # Assemble the sketch elements
            .clean()     # Clean up overlapping geometry
        )
    
        # That approach is also incorrect. Let me try a simpler approach:
        # Create two circles and combine them in the sketch
        base_sketch = cq.Sketch()
        base_sketch = base_sketch.circle(10).reset()
        base_sketch = base_sketch.moved(cq.Location(cq.Vector(8, 0, 0))).circle(10).reset()
    
        # Actually, let me check the documentation again. 
        # The correct way is to create multiple shapes and they will be combined:
        base_sketch = (
            cq.Sketch()
            .circle(10)  # First circle at origin
            .moved(cq.Location(cq.Vector(8, 0, 0)))  # Move to new location
            .circle(10)  # Second circle
            .clean()     # Clean up intersections
        )
    
        # Extrude the base sketch to create a 3D solid
        result = cq.Workplane("XY").placeSketch(base_sketch).extrude(5)
    
        # Create holes by cutting smaller circles
        hole_sketch = (
            cq.Sketch()
            .circle(4)  # First small circle at origin
            .moved(cq.Location(cq.Vector(8, 0, 0)))  # Move to new location
            .circle(4)  # Second small circle
        )
    
        # Cut the holes through the solid
        result = result.faces(">Z").workplane().placeSketch(hole_sketch).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00996457/gpt_generated.stl')
