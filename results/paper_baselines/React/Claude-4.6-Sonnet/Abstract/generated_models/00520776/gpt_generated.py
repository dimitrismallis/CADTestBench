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
        outer_radius = 20.0      # Outer cylinder radius
        outer_height = 40.0      # Cylinder height
        hole_radius = 2.0        # Very small hole radius
    
        # Step 1: Create the outer cylinder by extruding the outer circle
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(outer_height)
        )
    
        # Step 2: Draw a very small circle on the top face and negatively extrude (cut) it
        result = (
            result
            .faces(">Z")
            .workplane()
            .circle(hole_radius)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520776/gpt_generated.stl')
