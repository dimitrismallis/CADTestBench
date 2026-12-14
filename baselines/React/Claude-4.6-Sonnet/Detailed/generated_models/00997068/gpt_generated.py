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
        # Base dimensions
        base_length = 0.74801   # long dimension (X)
        base_width = 0.00875    # short dimension (Y) - this is the thin dimension
        base_height = 0.03125   # height (Z)
    
        # Cutout dimensions
        cutout_width = 0.1625   # along X (approx 1/4 of base_length)
        cutout_height = 0.0125  # along Z
        cutout_offset = 0.01875 # from left edge along X
    
        # Create the base box
        # Centered at origin by default, so it spans:
        # X: -base_length/2 to +base_length/2
        # Y: -base_width/2 to +base_width/2
        # Z: 0 to base_height (using centered=(True, True, False))
    
        base = (
            cq.Workplane("XY")
            .box(base_length, base_width, base_height, centered=(True, True, False))
        )
    
        # The cutout is towards the bottom right side
        # "bottom right" means: right side in X direction, bottom in Z direction
        # Positioned 0.01875 from the left edge
        # Left edge is at X = -base_length/2
        # So cutout starts at X = -base_length/2 + cutout_offset
        # Cutout center X = -base_length/2 + cutout_offset + cutout_width/2
    
        cutout_center_x = -base_length/2 + cutout_offset + cutout_width/2
        # Bottom right - cutout at the bottom of the shape (Z=0 side)
        # Cutout height = 0.0125, so it cuts from Z=0 upward by 0.0125
        cutout_center_z = cutout_height / 2
    
        # The cutout goes through the full width (Y direction)
        result = (
            base
            .faces(">Z")
            .workplane(offset=-(base_height - cutout_height))
            .center(cutout_center_x, 0)
            .rect(cutout_width, base_width)
            .cutBlind(cutout_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997068/gpt_generated.stl')
