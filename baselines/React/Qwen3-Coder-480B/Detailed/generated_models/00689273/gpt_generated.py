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
        # Define parameters
        cylinder_diameter = 0.651607
        cylinder_height = 0.325804
        block_width = 0.201998
        block_height = 0.065161
        block_length = 0.839006
        cylinder_radius = cylinder_diameter / 2
    
        # Create the base cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Create the rectangular block on top of the cylinder, extending outward
        # Positioned so it's centered on the top face but extends beyond the cylinder edge
        block = (
            cq.Workplane("XY", origin=(0, 0, cylinder_height/2))
            .rect(block_width, block_length)
            .extrude(block_height/2, both=True)  # extrude symmetrically in Z
            .translate((0, 0, cylinder_height/2))  # position on top surface
        )
    
        # Now translate the block so it extends outward from the cylinder edge
        # Move it along Y-axis so it extends beyond the cylinder radius
        block = block.translate((0, (cylinder_radius + block_length/2) - (block_length/2), 0))
    
        # Union the cylinder and block
        result = cylinder.union(block)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00689273/gpt_generated.stl')
