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
        # Whistle dimensions
        cyl_radius = 12.0      # cylinder radius
        cyl_height = 30.0      # cylinder length (along X axis)
    
        # Rectangular block (mouthpiece) dimensions
        block_length = 38.0    # longer than cylinder diameter (24mm), along X
        block_width  = 5.0     # narrow, along Y
        block_height = 3.5     # very short, along Z
    
        # Create the main cylinder with axis along X
        # Using cylinder which by default is along Z, then we'll work in XY plane
        # Let's place cylinder along Z axis for simplicity
        cylinder = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
        # cylinder is centered at origin, axis along Z, height along Z
        # So it goes from z=-15 to z=+15, radius 12 in XY
    
        # The "top" of the curved surface means the point at maximum Y (or X)
        # For a whistle, let's say the block extends from the top (max Y side)
        # The block sits at y = cyl_radius (touching the curved surface)
        # and extends outward (in +Y direction)
    
        # Block center position:
        # - X: centered at 0 (same center as cylinder)
        # - Y: cyl_radius + block_width/2 (sitting on top of curved surface, extending outward)
        # - Z: at the top portion - let's place it at the top half, centered at z=0
        #   Actually "top center" of curved surface - let's place it at z = cyl_height/2 - block_height/2
        #   meaning it sits at the very top edge of the cylinder
    
        # Place block at the top of the cylinder (max Z face area) extending outward in Y
        # Block center:
        block_cx = 0
        block_cy = cyl_radius + block_width / 2.0
        block_cz = cyl_height / 2.0 - block_height / 2.0  # flush with top of cylinder
    
        block = (
            cq.Workplane("XY")
            .box(block_length, block_width, block_height, centered=True)
            .translate((block_cx, block_cy, block_cz))
        )
    
        # Union the cylinder and block
        result = cylinder.union(block)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00689273/gpt_generated.stl')
