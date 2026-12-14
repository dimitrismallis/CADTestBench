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
        R = 15.0      # large circle radius
        r = 8.0       # small circle radius (for cutout)
        offset = 10.0 # distance from center to each circle center
        height = 5.0  # extrusion height
    
        # Center positions for the two circles
        cx1 = -offset / 2  # left circle center x
        cx2 =  offset / 2  # right circle center x
    
        # Create the outer profile using Sketch API:
        # Two overlapping large circles (union)
        outer_sketch = (
            cq.Sketch()
            .push([(cx1, 0)])
            .circle(R, mode="a")
            .reset()
            .push([(cx2, 0)])
            .circle(R, mode="a")
            .reset()
        )
    
        # Create the inner cutout profile:
        # Two overlapping small circles (union) - same centers
        inner_sketch = (
            cq.Sketch()
            .push([(cx1, 0)])
            .circle(r, mode="a")
            .reset()
            .push([(cx2, 0)])
            .circle(r, mode="a")
            .reset()
        )
    
        # Build the 3D model:
        # 1. Extrude the outer profile
        # 2. Cut the inner profile through the solid
        result = (
            cq.Workplane("XY")
            .placeSketch(outer_sketch)
            .extrude(height)
            .faces(">Z")
            .workplane()
            .placeSketch(inner_sketch)
            .cutBlind(-height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00996457/gpt_generated.stl')
