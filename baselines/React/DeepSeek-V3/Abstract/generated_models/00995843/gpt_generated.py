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
        base_radius = 20.0  # Radius of the base cylinder (mm)
        base_height = 10.0  # Height of the base cylinder (mm)
        top_radius = base_radius / 2  # Radius of top cylinder (mm)
        top_height = base_height * 0.7  # Height of top cylinder (mm)
        fillet_radius = 2.0  # Radius for fillet between tiers (mm)
        chamfer_size = 1.0  # Size of top edge chamfer (mm)
    
        # Create base cylinder
        result = (
            cq.Workplane("XY")
            .circle(base_radius)
            .extrude(base_height)
        )
    
        # Select the top circular edge of base cylinder for filleting
        result = (
            result
            .faces(">Z")  # Select top face of base cylinder
            .edges("%Circle")  # Select circular edge
            .fillet(fillet_radius)  # Add fillet to this edge
        )
    
        # Create top cylinder
        result = (
            result
            .faces(">Z")  # Select top face of base cylinder
            .workplane()  # Create new workplane on top face
            .circle(top_radius)  # Draw smaller circle
            .extrude(top_height)  # Extrude upwards
            .faces(">Z")  # Select top face
            .edges()  # Select all edges on top face
            .chamfer(chamfer_size)  # Add chamfer to top edge
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00995843/gpt_generated.stl')
