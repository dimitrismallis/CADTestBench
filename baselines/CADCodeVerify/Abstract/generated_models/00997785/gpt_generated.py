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
        hex_radius = 20      # Distance from center to vertex of hexagon
        hex_height = 10      # Height of hexagonal base
        square_size = 20     # Side length of the square (smaller than hexagon)
        square_height = 12   # Height of the square tier
        square_rotation = 45 # Degrees to rotate the square
    
        # Create hexagonal base
        result = (
            cq.Workplane("XY")
            .polygon(6, 2 * hex_radius)
            .extrude(hex_height)
        )
    
        # Move to top face, rotate workplane, and add square
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .transformed(rotate=(0, 0, square_rotation))
            .rect(square_size, square_size)
            .extrude(square_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997785/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997785/gpt_generated.step')
