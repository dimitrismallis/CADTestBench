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
        rect_length = 80.0      # length of the handle rectangle
        rect_width = 12.0       # width of the rectangle (handle thickness)
    
        # Circle radii at each end (larger than half the rect width)
        r1 = 18.0               # larger circle radius (one end)
        r2 = 14.0               # smaller circle radius (other end)
    
        height = 8.0            # extrusion height
    
        # Hole radii (inside the circles)
        hole_r1 = 10.0          # hole in larger circle
        hole_r2 = 7.5           # hole in smaller circle
    
        # The rectangle spans from -rect_length/2 to +rect_length/2 along X
        # Circle centers are at the ends of the rectangle
        cx1 = rect_length / 2   # center of larger circle (right end)
        cx2 = -rect_length / 2  # center of smaller circle (left end)
    
        # Build the profile using a Sketch
        # We'll create the profile as a union of:
        # - A rectangle
        # - Circle at right end (larger)
        # - Circle at left end (smaller)
    
        sketch = (
            cq.Sketch()
            .push([(cx1, 0)])
            .circle(r1, mode="a")
            .reset()
            .push([(cx2, 0)])
            .circle(r2, mode="a")
            .reset()
            .push([(0, 0)])
            .rect(rect_length, rect_width, mode="a")
            .reset()
        )
    
        # Extrude the sketch
        result = (
            cq.Workplane("XY")
            .placeSketch(sketch)
            .extrude(height)
        )
    
        # Add holes in the circular ends
        # Hole in larger circle (right end, cx1)
        result = (
            result
            .faces(">Z")
            .workplane()
            .moveTo(cx1, 0)
            .circle(hole_r1)
            .cutThruAll()
        )
    
        # Hole in smaller circle (left end, cx2)
        result = (
            result
            .faces(">Z")
            .workplane()
            .moveTo(cx2, 0)
            .circle(hole_r2)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997229/gpt_generated.stl')
