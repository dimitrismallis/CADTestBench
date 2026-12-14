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
        # Define dimensions
        outer_dia = 100  # mm
        inner_dia = 60   # mm
        height = 20      # mm
        fillet_radius = 2 # mm
    
        # Create the annulus (hollow cylinder)
        result = (
            cq.Workplane("XY")
            .circle(outer_dia/2)  # Outer radius
            .circle(inner_dia/2)  # Inner radius
            .extrude(height)      # Extrude height
        )
    
        # Add fillets to top and bottom outer edges
        result = (
            result
            .faces(">Z").edges("%Circle")  # Top outer edge
            .fillet(fillet_radius)
            .faces("<Z").edges("%Circle")  # Bottom outer edge
            .fillet(fillet_radius)
        )
    
        # Cleanly close the bottom
        result = (
            result
            .faces("<Z")          # Select bottom face
            .workplane()          # Create workplane on bottom
            .circle(outer_dia/2)  # Match outer diameter
            .cutBlind(-1)         # Cut upwards 1mm to close bottom
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520675/gpt_generated.stl')
