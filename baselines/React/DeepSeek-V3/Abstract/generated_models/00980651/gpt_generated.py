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
        # Clear parameters
        hex_flat_to_flat = 20.0  # Distance between parallel sides
        hex_height = 15.0
        cylinder_diameter = 15.0  # Explicit diameter
        cylinder_height = hex_height * 0.5  # Exactly half height
    
        # Calculate hexagon radius (distance from center to vertex)
        hex_radius = hex_flat_to_flat / math.sqrt(3)
    
        # Create hexagon and extrude with fillet
        hexagon = (
            cq.Workplane("XY")
            .polygon(6, hex_radius*2)  # Using radius diameter
            .extrude(hex_height)
            .edges("|Z")  # Select vertical edges
            .fillet(1.0)  # Add small fillet
        )
    
        # Add cylinder on top with fillet
        result = (
            hexagon.faces(">Z")
            .workplane()
            .circle(cylinder_diameter/2)
            .extrude(cylinder_height)
            .faces(">Z").edges()
            .fillet(0.5)  # Fillet top edge of cylinder
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00980651/gpt_generated.stl')
