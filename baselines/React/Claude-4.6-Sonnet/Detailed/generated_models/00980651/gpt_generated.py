import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # Parameters
        side_length = 1.47802  # hexagon side length
        hex_height = 0.5       # hexagon extrusion height
        cyl_diameter = 1.2     # cylinder diameter
        cyl_height = 0.25      # cylinder height (half of hex height)
    
        # Create the hexagonal prism
        # polygon() takes number of sides and diameter (circumscribed circle diameter)
        # For a regular hexagon, the circumscribed circle diameter = 2 * side_length
        hex_diameter = 2 * side_length
    
        hex_prism = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)
            .extrude(hex_height)
        )
    
        # Create the cylinder on top of the hexagon
        # The top face is at z = hex_height
        result = (
            hex_prism
            .faces(">Z")
            .workplane()
            .circle(cyl_diameter / 2)
            .extrude(cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00980651/gpt_generated.stl')
