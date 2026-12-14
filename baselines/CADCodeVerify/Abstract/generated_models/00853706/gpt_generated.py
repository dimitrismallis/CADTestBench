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
        hex1_dia = 30
        hex2_dia = 22
        hex3_dia = 15
        tri_dia  = 10
    
        hex1_h = 6
        hex2_h = 4.5
        hex3_h = 3
        tri_h  = 2
    
        # Rotation angles to avoid vertex alignment
        hex1_rot = 0
        hex2_rot = 15
        hex3_rot = 30
        tri_rot  = 20
    
        # Base hexagon
        result = (
            cq.Workplane("XY")
            .polygon(6, hex1_dia)
            .rotate((0,0,0), (0,0,1), hex1_rot)
            .extrude(hex1_h)
        )
    
        # Second hexagon, smaller, rotated, on top
        result = (
            result
            .faces(">Z").workplane()
            .polygon(6, hex2_dia)
            .rotate((0,0,0), (0,0,1), hex2_rot)
            .extrude(hex2_h)
        )
    
        # Third hexagon, even smaller, rotated, on top
        result = (
            result
            .faces(">Z").workplane()
            .polygon(6, hex3_dia)
            .rotate((0,0,0), (0,0,1), hex3_rot)
            .extrude(hex3_h)
        )
    
        # Triangle, smallest, rotated, on top
        result = (
            result
            .faces(">Z").workplane()
            .polygon(3, tri_dia)
            .rotate((0,0,0), (0,0,1), tri_rot)
            .extrude(tri_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00853706/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00853706/gpt_generated.step')
