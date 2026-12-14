import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define dimensions
        base_length = 80
        base_width = 30
        base_height = 5
        cylinder_radius = 5
        cylinder_height = 15
        cylinder_spacing = 20
        fillet_radius = 2
    
        # Create the rectangular base with fillets
        result = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
            .edges("|Z")  # Select vertical edges
            .fillet(fillet_radius)  # Round the edges
    
            # Add two cylinders on one end
            .faces(">Z")
            .workplane()
            .transformed(offset=(-(base_length/2 - 15), 0, 0))  # Center the cylinders
            .rarray(cylinder_spacing, 1, 2, 1)
            .circle(cylinder_radius)
            .extrude(cylinder_height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00986814/gpt_generated.stl')
