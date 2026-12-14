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
        length = 0.47368
        width = 0.31579
        height = 0.75
    
        cyl_diameter = 0.196206
        cyl_radius = cyl_diameter / 2
    
        # Top of cylinder is 0.146132 below top surface
        # So cylinder top is at z = height - 0.146132 = 0.603868 from bottom
        cyl_top_z = height - 0.146132  # = 0.603868
    
        # Slit parameters
        slit_width = 0.007895
        slit_depth = 0.196132  # from top surface down
    
        # Create the base rectangular block
        block = cq.Workplane("XY").box(length, width, height)
    
        # Create the cylindrical hole
        # The cylinder top is at cyl_top_z, and it goes through the entire block downward
        # We need to cut from cyl_top_z down through the block
        # The cylinder extends from cyl_top_z down to z=0 (bottom of block)
        # Height of cylinder cut = cyl_top_z = 0.603868
        cyl_height = cyl_top_z  # from bottom to cyl_top_z
    
        # Create cylinder centered at (0,0), from z=0 to z=cyl_top_z
        # We'll place the workplane at z = cyl_top_z and cut downward
        cyl_cut = (
            cq.Workplane("XY")
            .workplane(offset=cyl_top_z)
            .circle(cyl_radius)
            .extrude(cyl_height)  # this creates a solid cylinder
        )
    
        # Actually, let's use a simpler approach - create cylinder and cut
        # Place workplane at cyl_top_z and cut downward through the block
        block_with_hole = (
            block
            .faces(">Z")
            .workplane(offset=-(height - cyl_top_z))  # offset down from top face
            .circle(cyl_radius)
            .cutBlind(-cyl_top_z)  # cut downward through the block
        )
    
        # Create the slit
        # Slit extends from the circular hole to the shorter edge of the rectangle
        # Shorter edge is at x = ±length/2 (the edges with dimension 'width')
        # The slit goes from the hole edge to the shorter edge in the +X or -X direction
        # Let's say it goes to the +X shorter edge (x = length/2)
    
        # Slit starts at x = cyl_radius (edge of hole) and goes to x = length/2
        # But to be safe, let's make the slit span from x=0 to x=length/2 (it will be cut by the hole anyway)
        # Slit is centered at y=0, width=slit_width in Y direction
        # Slit depth from top = 0.196132, so height of slit = 0.196132
    
        slit_length = length / 2  # from center to shorter edge
        slit_height = slit_depth  # 0.196132
    
        # Create slit as a box cut from the top
        # Slit box: positioned from x=0 to x=length/2, centered at y=0, from top down to slit_depth
        # We'll create it as a box and cut
    
        # The slit box dimensions:
        # In X: from 0 to length/2 (slit_length = length/2)
        # In Y: slit_width centered at 0
        # In Z: from top (height) down to (height - slit_depth)
    
        # Create slit cutter - a thin box
        slit_cutter = (
            cq.Workplane("XY")
            .workplane(offset=height)
            .center(length / 4, 0)  # center of slit in X (from 0 to length/2)
            .rect(slit_length, slit_width)
            .extrude(slit_height)  # extrude downward... wait, need to go down
        )
    
        # Let me reconsider - use a box positioned correctly
        # Slit center in X: length/4 (from 0 to length/2)
        # Slit center in Z: height - slit_depth/2
        slit_center_x = length / 4
        slit_center_z = height - slit_depth / 2
    
        slit_box = (
            cq.Workplane("XY")
            .box(slit_length, slit_width, slit_height, centered=True)
            .translate((slit_center_x, 0, slit_center_z))
        )
    
        # Cut the slit from the block
        result = block_with_hole.cut(slit_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00034100/gpt_generated.stl')
