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
        square_size = 40
        cutout_radius = 20
        thickness = 8
    
        # Create the main square block
        block = cq.Workplane("XY").rect(square_size, square_size).extrude(thickness)
    
        # Create the quarter-circle cutout at the top-right corner
        # The center of the quarter-circle is at (square_size/2, square_size/2)
        # We'll make a cylinder and use cutBlind to remove it
        cutout = (
            cq.Workplane("XY")
            .center(square_size / 2, square_size / 2)
            .circle(cutout_radius)
            .extrude(thickness)
        )
    
        # Only want to cut the quarter that overlaps the corner, so intersect with a square in that corner
        corner_square = (
            cq.Workplane("XY")
            .center(square_size / 2 - cutout_radius / 2, square_size / 2 - cutout_radius / 2)
            .rect(cutout_radius, cutout_radius)
            .extrude(thickness)
        )
    
        quarter_cylinder = cutout.intersect(corner_square)
    
        # Subtract the quarter-cylinder from the block
        result = block.cut(quarter_cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00685823/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00685823/gpt_generated.step')
