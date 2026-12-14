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
        rect_length = 0.848067
        rect_width = 0.197368
        circle1_diam = 0.157782
        circle2_diam = 0.196626
        hole_diam = 0.094737
        extrude_height = 0.05  # Thickness for the wrench
    
        # Positions of the circle centers
        # Place circles at the ends of the rectangle
        x1 = -rect_length/2
        x2 = rect_length/2
    
        # Create the profile using the Sketch API
        sketch = cq.Sketch()
    
        # Add the first circle
        sketch = sketch.push([cq.Location(cq.Vector(x1, 0, 0))]).circle(circle1_diam/2, mode='a')
    
        # Add the second circle
        sketch = sketch.push([cq.Location(cq.Vector(x2, 0, 0))]).circle(circle2_diam/2, mode='a')
    
        # Connect the circles with a rectangle
        # The rectangle should connect the inner parts of the circles
        # Rectangle center is at (0,0) with length rect_length and width rect_width
        sketch = sketch.push([cq.Location(cq.Vector(0, 0, 0))]).rect(rect_length, rect_width, mode='a')
    
        # Reset the sketch selection
        sketch = sketch.reset()
    
        # Extrude the sketch to create the 3D shape
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_height)
    
        # Create holes in the circular ends
        # Hole in the first circle (smaller one)
        result = result.faces(">Z").workplane() \
            .center(x1, 0) \
            .hole(hole_diam)
    
        # Hole in the second circle (larger one)
        result = result.faces(">Z").workplane() \
            .center(x2, 0) \
            .hole(hole_diam)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997229/gpt_generated.stl')
