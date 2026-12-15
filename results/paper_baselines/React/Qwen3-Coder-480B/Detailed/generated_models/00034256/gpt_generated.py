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
        # Create a U-shaped clamping bracket with correct orientation
    
        # Base dimensions: length 0.75 (along X), width 0.3 (along Y)
        # Wall thickness: 0.05
    
        # Create the U-channel as one piece
        # Start with a solid block: 0.75 x 0.3 x 0.15
        base_block = cq.Workplane("XY").rect(0.75, 0.3).extrude(0.15)
    
        # Cut out the U-channel (leaving walls of 0.05 thickness)
        # Cut out a rectangle: (0.75 - 0.05) x (0.3 - 0.1) = 0.7 x 0.2
        # Positioned to leave 0.05 thickness on bottom and both sides, open at one end
        u_channel_cut = (
            cq.Workplane("XY")
            .center(0.025, 0)  # Offset to leave 0.05 thickness on the "back" side
            .rect(0.7, 0.2)    # Inner dimensions
            .extrude(0.15)
        )
    
        # Create the U-shape by cutting the channel from the block
        u_shape_base = base_block.cut(u_channel_cut)
    
        # Now add the closing piece at the open end
        # The closing piece should be wider than the U's width (0.3) by 0.45 units
        # So width = 0.3 + 0.45 = 0.75 units
        # Position it at the open end of the U (at X = 0.35, which is half of 0.7 length)
        # But actually, let's position it at the front end of the U
    
        # The closing piece: width 0.75, thickness 0.05, height 0.45
        # Positioned at the open end (X = 0.375, which is half of 0.75)
        closing_piece = (
            cq.Workplane("XY")
            .center(0.375, 0)  # At the open end
            .rect(0.05, 0.75)  # Thickness 0.05, width 0.75 (perpendicular to U)
            .extrude(0.45)     # Total height 0.45
        )
    
        # Combine the U-base with the closing piece
        result = u_shape_base.union(closing_piece)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00034256/gpt_generated.stl')
