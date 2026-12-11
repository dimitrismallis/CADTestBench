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
        cyl_diameter = 24
        cyl_height = 10
        block_length = 32  # longer than cylinder diameter
        block_width = 8    # narrow
        block_height = 5   # very short
    
        # Create the main cylinder (whistle body)
        body = cq.Workplane("XY").cylinder(cyl_height, cyl_diameter / 2)
    
        # Position the block so it extrudes from the top, center, and out from one sector
        # The block's bottom is flush with the top of the cylinder
        # The block is centered in Y, and its X origin is at the cylinder's center
        # We'll move it so its back edge is flush with the cylinder's curved surface
        block_offset = cyl_diameter / 2  # move block so its back edge is at cylinder's surface
    
        block = (
            cq.Workplane("XY")
            .box(block_length, block_width, block_height, centered=(False, True, False))
            .translate((block_offset, 0, cyl_height))
        )
    
        # Combine the two
        result = body.union(block)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00689273/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00689273/gpt_generated.step')
