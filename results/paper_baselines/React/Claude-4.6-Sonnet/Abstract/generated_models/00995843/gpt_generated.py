import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        large_radius = 20.0      # radius of the large base cylinder
        large_height = 20.0      # height of the large base cylinder
        small_radius = 10.0      # half the radius of the large cylinder
        small_height = 10.0      # smaller height for the top cylinder
    
        # Create the large base cylinder by sketching a circle and extruding
        result = (
            cq.Workplane("XY")
            .circle(large_radius)
            .extrude(large_height)
            # Move to the top face of the large cylinder
            .faces(">Z")
            .workplane()
            # Draw the smaller circle centered at the same point
            .circle(small_radius)
            # Extrude the smaller circle outward (upward) by a smaller amount
            .extrude(small_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00995843/gpt_generated.stl')
