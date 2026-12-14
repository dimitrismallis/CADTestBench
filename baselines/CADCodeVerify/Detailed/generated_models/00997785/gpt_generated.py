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
        hex_side = 1.50001
        hex_height = 0.409382
        square_side = 0.867904
        square_height = 0.272921
    
        # Calculate the diameter (distance across flats) for the hexagon
        # For a regular hexagon, diameter across flats = 2 * side * cos(pi/6)
        hex_diameter = 2 * hex_side * math.cos(math.pi / 6)
    
        # Create the base hexagon
        result = (
            cq.Workplane("XY")
            .polygon(6, 2 * hex_side * math.cos(math.pi / 6))
            .extrude(hex_height)
        )
    
        # Create the rotated square on top
        # Move to the top face, create a workplane, draw the square, rotate by 45 deg, extrude
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(square_side, square_side)
            .rotate((0,0,0), (0,0,1), 45)
            .extrude(square_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997785/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997785/gpt_generated.step')
