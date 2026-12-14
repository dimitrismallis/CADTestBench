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
        # Create base rectangle and extrude first
        tag = (
            cq.Workplane("XY")
            .rect(1.08869, 0.870954)  # Create base rectangle
            .extrude(0.108869)  # Extrude to specified height first
        )
    
        # Fillet all edges of the top face
        tag = (
            tag.faces(">Z")  # Select top face
            .edges()  # Select all edges of the top face
            .fillet(0.217746)  # Fillet these edges
        )
    
        # Add circular cutout near top edge
        tag = (
            tag.faces(">Z").workplane()  # Select top face
            .moveTo(0.228625 - (1.08869/2), 0)  # Offset from left edge (convert to center-based coordinate)
            .circle(0.195965/2)  # Create circle with specified diameter
            .cutThruAll()  # Cut through entire thickness
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670266/gpt_generated.stl')
