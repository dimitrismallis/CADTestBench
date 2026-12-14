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
        outer_radius = 20      # outer radius in mm
        inner_radius = 12      # medium inner radius (about 60% of outer)
        length = 200           # very long cylinder
    
        # Create the hollow cylinder by extruding an annular (ring) profile
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)       # outer circle
            .circle(inner_radius)       # inner circle (creates a hole)
            .extrude(length)            # extrude to create the hollow cylinder
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00008138/gpt_generated.stl')
