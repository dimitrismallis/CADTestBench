import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # Ring parameters
        ring_radius = 10.0      # radius from center to middle of ring band (mm)
        tube_radius = 2.0       # radius of the ring's cross-section (tube thickness)
    
        # Create a circle cross-section offset from the origin in the XZ plane,
        # then revolve it 360 degrees around the Z axis to form a torus (ring)
        ring = (
            cq.Workplane("XZ")
            .center(ring_radius, 0)   # offset the circle center from the Z axis
            .circle(tube_radius)       # cross-section circle
            .revolve(360, (0, 0, 0), (0, 0, 1))  # revolve around Z axis
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00005358/gpt_generated.stl')
