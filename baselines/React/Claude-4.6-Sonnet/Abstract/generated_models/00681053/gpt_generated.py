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
        # Book parameters
        page_width = 80.0       # width of each page
        page_thickness = 3.0    # thickness of each page
        book_depth = 120.0      # depth of book (extrusion length)
    
        # Opening angle: total angle between pages (obtuse)
        # Each page makes half_angle with the vertical spine
        total_angle_deg = 150.0  # obtuse opening angle
        half_angle = math.radians(total_angle_deg / 2.0)  # 75 degrees from center
    
        # The spine is at the top center
        # Pages open downward/outward
        # In the XZ plane (profile), spine at origin
        # Right page goes to the right at half_angle from vertical (Z axis)
    
        # Right page direction (from spine outward)
        rx = math.sin(half_angle)   # x component
        rz = -math.cos(half_angle)  # z component (going down/outward)
    
        # Left page direction (mirror of right)
        lx = -rx
        lz = rz
    
        # Perpendicular to right page (for thickness)
        # Perpendicular rotated 90° CCW from page direction
        rpx = -rz   # perpendicular x
        rpz = rx    # perpendicular z
    
        # Perpendicular to left page
        lpx = rz    # perpendicular x (mirror)
        lpz = rx    # perpendicular z
    
        # Define the cross-section polygon (in XZ plane, Y is extrusion direction)
        # Spine point (top center, shared edge)
        # Right page: 4 corners
        # Left page: 4 corners
        # They share the spine edge (top inner corners)
    
        # Spine inner top-right corner: (0, 0)
        # Spine inner top-left corner: (0, 0) -- same point, they share the spine edge
    
        # Actually, let me define the full closed profile:
        # Starting at spine top (0, 0), going clockwise:
    
        # Spine top point (where pages meet at the top)
        spine_top = (0.0, 0.0)
    
        # Right page outer top corner (offset by thickness perpendicular to page)
        r_top_outer = (
            spine_top[0] + rpx * page_thickness,
            spine_top[1] + rpz * page_thickness
        )
    
        # Right page outer bottom corner
        r_bot_outer = (
            r_top_outer[0] + rx * page_width,
            r_top_outer[1] + rz * page_width
        )
    
        # Right page inner bottom corner
        r_bot_inner = (
            spine_top[0] + rx * page_width,
            spine_top[1] + rz * page_width
        )
    
        # Left page outer top corner
        l_top_outer = (
            spine_top[0] + lpx * page_thickness,
            spine_top[1] + lpz * page_thickness
        )
    
        # Left page outer bottom corner
        l_bot_outer = (
            l_top_outer[0] + lx * page_width,
            l_top_outer[1] + lz * page_width
        )
    
        # Left page inner bottom corner
        l_bot_inner = (
            spine_top[0] + lx * page_width,
            spine_top[1] + lz * page_width
        )
    
        # Build the profile as a closed wire in the XZ plane
        # The profile goes: spine_top -> r_top_outer -> r_bot_outer -> r_bot_inner -> spine_top
        # and: spine_top -> l_top_outer -> l_bot_outer -> l_bot_inner -> spine_top
        # Combined as one closed polygon
    
        # Full polygon (clockwise from spine top):
        # spine_top, r_top_outer, r_bot_outer, r_bot_inner, l_bot_inner, l_bot_outer, l_top_outer, back to spine_top
    
        pts = [
            spine_top,
            r_top_outer,
            r_bot_outer,
            r_bot_inner,
            l_bot_inner,
            l_bot_outer,
            l_top_outer,
        ]
    
        # Create the profile in XZ plane (using X and Z coordinates)
        # In CadQuery XZ plane, the 2D coords map to (x, z) in 3D
        # We'll work in XY plane and then the extrusion goes in Z
        # So our profile X -> X, our profile Z -> Y in the workplane
    
        # Map: profile (x, z) -> workplane (x, y)
        pts_2d = [(p[0], p[1]) for p in pts]
    
        # Build the closed polygon
        profile = (
            cq.Workplane("XY")
            .moveTo(pts_2d[0][0], pts_2d[0][1])
            .lineTo(pts_2d[1][0], pts_2d[1][1])
            .lineTo(pts_2d[2][0], pts_2d[2][1])
            .lineTo(pts_2d[3][0], pts_2d[3][1])
            .lineTo(pts_2d[4][0], pts_2d[4][1])
            .lineTo(pts_2d[5][0], pts_2d[5][1])
            .lineTo(pts_2d[6][0], pts_2d[6][1])
            .close()
            .extrude(book_depth)
        )
    
        return profile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00681053/gpt_generated.stl')
