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
        length = 120.0   # long dimension
        width = 30.0     # short dimension
        height = 8.0     # extrusion height (thickness)
        hole_diameter = 8.0
        hole_margin = 15.0  # distance from each end to hole center
    
        # Create the long rectangle and extrude it
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        # Add two holes near each end of the rectangle
        # Holes are positioned along the length axis (X), near the ends
        result = (
            result
            .faces(">Z")
            .workplane()
            .pushPoints([
                (-(length / 2 - hole_margin), 0),   # near left end
                ( (length / 2 - hole_margin), 0),   # near right end
            ])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00033624/gpt_generated.stl')
