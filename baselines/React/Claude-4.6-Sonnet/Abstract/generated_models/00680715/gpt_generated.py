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
        outer_radius = 10.0   # outer radius of the ring
        inner_radius = 6.0    # inner radius of the ring (hole)
        extrude_length = 30.0 # length to extrude along x-axis
    
        # Create the ring profile on the YZ plane (so extrusion goes along X-axis)
        # The ring is an annulus: outer circle minus inner circle
        result = (
            cq.Workplane("YZ")
            .circle(outer_radius)   # outer circle
            .circle(inner_radius)   # inner circle (creates a hole when extruded)
            .extrude(extrude_length)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00680715/gpt_generated.stl')
