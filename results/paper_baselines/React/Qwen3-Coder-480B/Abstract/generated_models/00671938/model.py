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
        # Create a sketch with two overlapping circles
        sketch = cq.Sketch()
        sketch.circle(10)  # First circle with radius 10
        sketch.circle(8).moved(cq.Location(cq.Vector(5, 0, 0)))  # Second circle with radius 8, moved to overlap
    
        # The sketch automatically unions overlapping shapes, so we can extrude directly
        result = cq.Workplane("XY").placeSketch(sketch).extrude(20)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
