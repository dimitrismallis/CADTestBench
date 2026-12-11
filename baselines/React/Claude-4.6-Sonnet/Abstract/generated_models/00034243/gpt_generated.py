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
        disc_radius = 30       # radius of the main disc
        disc_height = 8        # height/thickness of the disc
        hole_diameter = 6      # diameter of the small holes
        hole_spacing = 20      # half-spacing from center (holes at ±20, ±20)
    
        # Create the main disc by extruding a circle
        disc = (
            cq.Workplane("XY")
            .circle(disc_radius)
            .extrude(disc_height)
        )
    
        # Add four holes positioned in a square pattern on the top face
        result = (
            disc
            .faces(">Z")
            .workplane()
            .rect(hole_spacing * 2, hole_spacing * 2, forConstruction=True)
            .vertices()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00034243/gpt_generated.stl')
