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
        length = 60.0   # larger dimension of the base rectangle
        width = 30.0    # smaller dimension (depth)
        height = 40.0   # height of the block
    
        # Cutout dimensions
        # Larger side of cutout is ~2/3 of the larger side of original rectangle
        cutout_length = length * (2/3)  # ~40mm
        cutout_width = width            # same depth as the block
        cutout_height = height * 0.75   # cut 75% of the height (leaving the bottom of the U)
    
        # Step 1: Create the base rectangular block
        base = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Step 2: Create the cutout
        # The cutout is centered horizontally (middle of the rectangle)
        # and connected to the top edge (starts from the top face going down)
        # cutout_length = 40mm centered at x=0
        # cutout is connected to top edge, so it spans the full width (depth) of the block
    
        result = (
            base
            .faces(">Z")           # select top face
            .workplane()           # create workplane on top face
            .center(0, 0)          # center at origin of top face
            .rect(cutout_length, cutout_width)  # sketch the cutout rectangle
            .cutBlind(cutout_height)            # cut downward into the block
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00682073/gpt_generated.stl')
