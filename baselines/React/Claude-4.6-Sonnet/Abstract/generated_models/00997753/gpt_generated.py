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
        outer_size = 80.0       # outer square side length
        inner_size = 74.0       # inner square side length (3mm wall on each side)
        height = 40.0           # extrusion height
        outer_radius = 6.0      # corner radius for outer square
        inner_radius = 4.0      # corner radius for inner square
    
        # Outer profile: rounded rectangle using Sketch API
        outer_sketch = (
            cq.Sketch()
            .rect(outer_size, outer_size)
            .vertices()
            .fillet(outer_radius)
        )
    
        # Inner profile: slightly smaller rounded rectangle using Sketch API
        inner_sketch = (
            cq.Sketch()
            .rect(inner_size, inner_size)
            .vertices()
            .fillet(inner_radius)
        )
    
        # Create the mold body by extruding the outer sketch
        mold = (
            cq.Workplane("XY")
            .placeSketch(outer_sketch)
            .extrude(height)
        )
    
        # Cut the inner cavity from the top face downward through the full height
        mold = (
            mold
            .faces(">Z")
            .workplane()
            .placeSketch(inner_sketch)
            .cutBlind(height)
        )
    
        return mold
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997753/gpt_generated.stl')
