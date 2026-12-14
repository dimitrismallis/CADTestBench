import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the base cylinder
        cylinder_diameter = 0.651607
        cylinder_height = 0.325804
        whistle = cq.Workplane("XY").cylinder(cylinder_height, cylinder_diameter/2)
    
        # Create the rectangular block
        block_width = 0.201998
        block_height = 0.065161
        block_length = 0.839006
    
        # Position the block tangent to the cylinder's side
        block = (cq.Workplane("XZ")
                 .box(block_length, block_height, block_width, centered=True)
                 .translate((cylinder_diameter/2, 0, cylinder_height/2))
                )
    
        # Combine the cylinder and block
        final_result = whistle.union(block)
    
        # Select the edges where cylinder and block meet and add fillet
        final_result = (final_result
                       .edges("|Y and >X")
                       .fillet(0.02)  # Smaller fillet radius for better success
                      )
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00689273/gpt_generated.stl')
