import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        sq_size = 40.0       # square side length
        sq_height = 5.0      # square extrusion height
        wall_thickness = 2.0 # wall thickness for hollowing
    
        # Center circle parameters
        center_circle_r = 5.0
        center_circle_h = 3.5  # slightly less than sq_height
    
        # Corner circle parameters
        corner_circle_r = 3.5   # slightly smaller than center circle
        corner_circle_h = 2.5   # slightly less than sq_height
        corner_offset = 14.0    # distance from center to corner circle center
    
        # 1. Create the square base (extruded square)
        base = cq.Workplane("XY").rect(sq_size, sq_size).extrude(sq_height)
    
        # 2. Hollow out the inside WITHOUT removing the top
        # Cut an inner box that leaves walls on all sides and keeps top and bottom
        inner_size = sq_size - 2 * wall_thickness
        inner_height = sq_height - 2 * wall_thickness  # leaves top and bottom walls
    
        # The inner cutout starts at wall_thickness from bottom
        inner_cut = (
            cq.Workplane("XY")
            .workplane(offset=wall_thickness)  # start above the bottom wall
            .rect(inner_size, inner_size)
            .extrude(inner_height)
        )
    
        base = base.cut(inner_cut)
    
        # 3. Center circle at the bottom, extruded slightly less than the square
        # Centered at bottom (XY plane, z=0), extruded upward
        center_cyl = (
            cq.Workplane("XY")
            .circle(center_circle_r)
            .extrude(center_circle_h)
        )
    
        base = base.union(center_cyl)
    
        # 4. Four corner circles on top of the square
        # Positioned near corners, symmetric
        # Top face is at z = sq_height
        # Corner positions (symmetric around center)
        corner_positions = [
            ( corner_offset,  corner_offset),
            (-corner_offset,  corner_offset),
            ( corner_offset, -corner_offset),
            (-corner_offset, -corner_offset),
        ]
    
        for (cx, cy) in corner_positions:
            corner_cyl = (
                cq.Workplane("XY")
                .workplane(offset=sq_height)  # start at top of square
                .center(cx, cy)
                .circle(corner_circle_r)
                .extrude(corner_circle_h)
            )
            base = base.union(corner_cyl)
    
        return base
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00852000/gpt_generated.stl')
