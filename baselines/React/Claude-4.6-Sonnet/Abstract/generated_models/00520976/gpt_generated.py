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
        large_size = 50.0       # large square side length
        small_size = 10.0       # small square side length (1/5th of large)
        extrude_height = 20.0   # extrusion height for large square
    
        # Large square centered at origin, extruded along Z
        result = cq.Workplane("XY").rect(large_size, large_size).extrude(extrude_height)
    
        # The large square's top-right corner is at (25, 25)
        # Small square's top-right corner must touch (25, 25)
        # Small square center = (25 - small_size/2, 25 - small_size/2) = (20, 20)
        small_center_x = large_size / 2 - small_size / 2  # = 20
        small_center_y = large_size / 2 - small_size / 2  # = 20
    
        # Cut the small square from the top face downward (negative extrude = cut)
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(small_center_x, small_center_y)
            .rect(small_size, small_size)
            .cutBlind(-extrude_height)  # cut all the way through
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520976/gpt_generated.stl')
