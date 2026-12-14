import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        length = 100.0       # same length for both rectangles
        width_bottom = 60.0  # width of the bottom rectangle
        width_top = 40.0     # slightly smaller width for the top rectangle
        extrude_height = 20.0  # same extrusion height for both
    
        # Create the bottom rectangle and extrude it
        result = (
            cq.Workplane("XY")
            .rect(length, width_bottom)
            .extrude(extrude_height)
        )
    
        # Create the top rectangle on top of the first extrusion
        # The second rectangle has the same length but smaller width
        # Centered at the same XY position, placed on top of the first tier
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(length, width_top)
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00984833/gpt_generated.stl')
