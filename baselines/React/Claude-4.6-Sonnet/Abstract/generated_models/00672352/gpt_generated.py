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
        length = 80.0
        width = 50.0
        height = 5.0       # marginal extrusion
        hole_diameter = 6.0
        margin = 8.0       # margin from edges for hole center
    
        # Create the rectangular base with marginal extrusion
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
            # Select the top face and create a workplane
            .faces(">Z")
            .workplane()
            # Move to top-right corner area
            .center((length / 2) - margin, (width / 2) - margin)
            # Draw the circular hole
            .circle(hole_diameter / 2)
            .cutBlind(-height)  # cut through the full height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00672352/gpt_generated.stl')
