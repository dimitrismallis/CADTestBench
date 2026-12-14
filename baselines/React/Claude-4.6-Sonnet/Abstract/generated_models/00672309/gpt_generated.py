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
        outer_radius = 10.0
        inner_radius = 5.0   # half of outer radius
        height = 10.0
        channel_size = 3.0   # small square channel size
    
        # Step 1: Create the outer cylinder by extruding a circle
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(height)
        )
    
        # Step 2: Cut the central hole (smaller circle, radius = half of outer)
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutBlind(-height)
        )
    
        # Step 3: Create a small square channel connected to the outer edge
        # The square is centered at the outer edge of the cylinder (at x = outer_radius)
        # and cuts through the full height
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(outer_radius, 0)  # move to the outer edge
            .rect(channel_size, channel_size)
            .cutBlind(-height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00672309/gpt_generated.stl')
