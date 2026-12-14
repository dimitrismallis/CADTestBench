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
        # Create the base rectangle and extrude it first
        result = (
            cq.Workplane("XY")
            .rect(0.875, 0.15)  # Create base rectangle
            .extrude(1.5)       # Extrude to height first to create a solid
        )
    
        # Now fillet the vertical edges on one long side
        result = (
            result
            .faces(">Y")        # Select the +Y face
            .edges("|Z")        # Select its vertical edges
            .fillet(0.25)       # Fillet these edges
        )
    
        # Add two holes near the rounded corners
        result = (
            result.faces(">Z")  # Select top face
            .workplane()
            .transformed(offset=(-0.639071, 0, -0.639071))  # Apply offset
            .rarray(0.5, 1, 2, 1)  # Create two holes spaced along X axis
            .hole(0.3)         # Create holes with diameter 0.3
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00986712/gpt_generated.stl')
