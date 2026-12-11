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
        # Convert all inch measurements to mm
        square_size = 1.3125 * 25.4
        square_height = 0.0625 * 25.4
        hole_dia = 0.05 * 25.4
        hole_offset = square_size/2 - hole_dia  # Position holes near corners
    
        cylinder_od = 1.0 * 25.4
        cylinder_id = 0.9375 * 25.4
        cylinder_height = 0.6875 * 25.4
        z_translation = 0.03125 * 25.4
    
        # Create square base with holes
        base = (
            cq.Workplane("XY")
            .box(square_size, square_size, square_height)
            .faces(">Z").workplane()
            .pushPoints([
                (hole_offset, hole_offset),
                (-hole_offset, hole_offset),
                (-hole_offset, -hole_offset),
                (hole_offset, -hole_offset)
            ])
            .hole(hole_dia)
        )
    
        # Create hollow cylinder that extends through the square
        cylinder = (
            cq.Workplane("XY")
            .circle(cylinder_od/2)
            .circle(cylinder_id/2)
            .extrude(cylinder_height)
            .translate((0, 0, -cylinder_height/2 + square_height/2))
        )
    
        # Combine parts and apply final translation
        result = base.union(cylinder)
        result = result.translate((0, 0, z_translation))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00983173/gpt_generated.stl')
