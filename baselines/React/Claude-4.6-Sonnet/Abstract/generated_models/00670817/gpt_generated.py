import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_radius = 20.0      # outer circle radius
        inner_radius = 10.0      # hole radius = half of outer radius
        thickness = 5.0          # extrusion height (small amount)
    
        # Create the circular disk and cut a hole at the center
        result = (
            cq.Workplane("XY")
            .circle(outer_radius)       # draw outer circle
            .extrude(thickness)         # extrude by small amount
            .faces(">Z")
            .workplane()
            .circle(inner_radius)       # draw inner circle (hole)
            .cutThruAll()               # cut through the entire solid
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670817/gpt_generated.stl')
