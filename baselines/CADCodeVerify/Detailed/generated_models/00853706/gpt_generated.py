import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def hex_radius_from_side(side_length):
        # For a regular hexagon, radius = side_length
        return side_length
    
    def create_cad() -> cq.Workplane:
        # Parameters
        hex1_side = 1.15342
        hex1_height = 0.249723
    
        hex2_side = 0.865066
        hex2_height = 0.199778
    
        hex3_side = 0.576711
        hex3_height = 0.099889
    
        tri_radius = 0.228054  # effective radius for triangle
        tri_height = 0.079911
    
        # Rotation angles (degrees) for each layer to avoid vertex alignment
        hex1_rot = 0
        hex2_rot = 15
        hex3_rot = 30
        tri_rot = 45
    
        # Start with the base hexagon
        result = (
            cq.Workplane("XY")
            .polygon(6, 2 * hex_radius_from_side(hex1_side))
            .rotate((0,0,0), (0,0,1), hex1_rot)
            .extrude(hex1_height)
        )
    
        # Second hexagon, on top, slightly rotated
        result = (
            result
            .faces(">Z").workplane()
            .polygon(6, 2 * hex_radius_from_side(hex2_side))
            .rotate((0,0,0), (0,0,1), hex2_rot)
            .extrude(hex2_height)
        )
    
        # Third hexagon, on top, slightly rotated
        result = (
            result
            .faces(">Z").workplane()
            .polygon(6, 2 * hex_radius_from_side(hex3_side))
            .rotate((0,0,0), (0,0,1), hex3_rot)
            .extrude(hex3_height)
        )
    
        # Triangle, on top, slightly rotated
        result = (
            result
            .faces(">Z").workplane()
            .polygon(3, 2 * tri_radius)
            .rotate((0,0,0), (0,0,1), tri_rot)
            .extrude(tri_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00853706/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00853706/gpt_generated.step')
