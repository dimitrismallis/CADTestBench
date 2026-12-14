import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_radius = 30.0   # outer radius in mm
        inner_radius = 22.0   # inner radius in mm
        height = 50.0         # height in mm
    
        # Create the hollow cylinder by extruding an annular (ring) profile
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)       # outer circle
            .circle(inner_radius)       # inner circle (creates a hole in the profile)
            .extrude(height)            # extrude to form hollow cylinder
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00004495/gpt_generated.stl')
