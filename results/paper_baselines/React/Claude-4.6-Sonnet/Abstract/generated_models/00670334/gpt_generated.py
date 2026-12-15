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
        length = 80.0   # rectangle length (X)
        width  = 50.0   # rectangle width (Y)
        height = 10.0   # extrusion height (Z)
        hole_diameter = 15.0  # diameter of the center hole
    
        # Create the rectangular solid by sketching a rectangle and extruding it,
        # then cut a circular hole at the center of the top face.
        result = (
            cq.Workplane("XY")
            .rect(length, width)          # 2D rectangle sketch centered at origin
            .extrude(height)              # extrude to create the 3D solid
            .faces(">Z")                  # select the top face
            .workplane()                  # set workplane on top face
            .hole(hole_diameter)          # cut a through-hole at the center
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670334/gpt_generated.stl')
