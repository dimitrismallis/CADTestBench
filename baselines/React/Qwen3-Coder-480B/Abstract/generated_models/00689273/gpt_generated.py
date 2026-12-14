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
        cylinder_height = 20
        cylinder_diameter = 40
        cylinder_radius = cylinder_diameter / 2
        block_length = 50   # Longer than cylinder diameter (40mm)
        block_width = 5     # Narrow dimension
        block_height = 3    # Very short dimension
    
        # Create the main cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_radius)
    
        # Create the rectangular block extruding outward from the side of the cylinder
        # Position it at the top center of the cylinder, sticking out to the side
        block = (
            cq.Workplane("XY")
            .center(cylinder_radius, 0)  # Move to the surface of the cylinder
            .box(block_length, block_width, block_height, centered=(False, True, False))
            .translate((block_length/2 - cylinder_radius, 0, cylinder_height/2 - block_height/2))
        )
    
        # Union the block with the cylinder
        whistle = cylinder.union(block)
    
        return whistle
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00689273/gpt_generated.stl')
