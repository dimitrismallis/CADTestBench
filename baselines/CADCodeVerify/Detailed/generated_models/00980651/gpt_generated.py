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
        # Hexagon parameters
        n_sides = 6
        side_length = 1.47802
        hex_height = 0.5
    
        # Calculate the diameter of the circumscribed circle for the hexagon
        # For a regular hexagon, side = R, so diameter = 2*R = 2*side_length / (2*sin(pi/n))
        # But for a regular polygon, the radius (R) = side_length / (2*sin(pi/n))
        circ_radius = side_length / (2 * math.sin(math.pi / n_sides))
        circ_diameter = 2 * circ_radius
    
        # Cylinder parameters
        cyl_diameter = 1.2
        cyl_height = 0.25
    
        # Create the hexagon and extrude
        hexagon = (
            cq.Workplane("XY")
            .polygon(n_sides, circ_diameter)
            .extrude(hex_height)
        )
    
        # Place the cylinder on top, centered
        result = (
            hexagon
            .faces(">Z")
            .workplane()
            .circle(cyl_diameter / 2)
            .extrude(cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00980651/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00980651/gpt_generated.step')
