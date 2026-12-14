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
        # Lego 1x1 elongated brick parameters
        square_side = 8.0  # mm (standard Lego 1x1)
        brick_height = 15.2  # mm (almost twice the side)
        wall_thickness = 1.5  # mm (typical Lego wall)
        stud_diameter = 4.8  # mm (standard Lego stud)
        stud_height = brick_height / 7  # about 1/7th the brick height
    
        # Main body (solid)
        brick = (
            cq.Workplane("XY")
            .box(square_side, square_side, brick_height, centered=(True, True, False))
        )
    
        # Hollow out from the bottom, leaving top face
        inner_height = brick_height - wall_thickness  # leave wall at top
        hollow = (
            cq.Workplane("XY")
            .box(
                square_side - 2 * wall_thickness,
                square_side - 2 * wall_thickness,
                inner_height,
                centered=(True, True, False),
            )
            .translate((0, 0, wall_thickness))
        )
        brick = brick.cut(hollow)
    
        # Add stud on top
        stud = (
            cq.Workplane("XY", origin=(0, 0, brick_height))
            .circle(stud_diameter / 2)
            .extrude(stud_height)
        )
    
        # Combine brick and stud
        result = brick.union(stud)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520726/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520726/gpt_generated.step')
