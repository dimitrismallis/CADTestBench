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
        # Define circle parameters
        radius = 15.0
        # Offset each circle so they overlap (offset < 2*radius means they intersect)
        offset = 15.0  # distance from center to each circle's center
        extrude_height = 20.0
    
        # Use the Sketch API to create two overlapping circles and fuse them
        s = (
            cq.Sketch()
            .circle(radius)                          # first circle centered at origin
            .push([(offset, 0)])                     # push a point offset in X
            .circle(radius)                          # second circle centered at (offset, 0)
            .clean()
        )
    
        # Extrude the sketch
        result = (
            cq.Workplane("XY")
            .placeSketch(s)
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00671938/gpt_generated.stl')
