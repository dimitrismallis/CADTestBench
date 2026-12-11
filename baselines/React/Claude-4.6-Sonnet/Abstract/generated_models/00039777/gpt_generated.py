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
        # Create a pentagon-like shape where the top two edges each have a slight kink
        # making them into two edges at an obtuse angle very close to 180 degrees
    
        # Regular pentagon vertices (centered at origin, flat bottom)
        # Pentagon with one vertex pointing up
        # Let's use a flat-bottom pentagon: vertices at angles 90, 162, 234, 306, 18 degrees
        # Actually, let's use flat-bottom: bottom edge horizontal
        # Vertices at angles: 90+36=126, 90+36+72=198, 270, 342, 54 (starting from top)
    
        # Let's define a flat-bottom pentagon
        # Angles from center: 90, 90+72=162, 162+72=234, 234+72=306, 306+72=378=18
        # But for flat bottom, rotate so bottom edge is horizontal
        # Flat bottom pentagon: vertices at 54, 126, 198, 270, 342 degrees (offset by -18 from standard)
    
        R = 30  # circumradius
    
        # Flat-bottom pentagon: bottom edge horizontal
        # Vertex angles (degrees from +X axis):
        angles_deg = [90, 90 + 72, 90 + 144, 90 + 216, 90 + 288]
        # = [90, 162, 234, 306, 18]
        # This gives top vertex at 90 degrees
        # Let's reorder to go clockwise from top-left for clarity
        # Actually let's just compute all 5 vertices
    
        vertices = []
        for a in angles_deg:
            rad = math.radians(a)
            x = R * math.cos(rad)
            y = R * math.sin(rad)
            vertices.append((x, y))
    
        # vertices[0] = top (90°)
        # vertices[1] = upper-left (162°)
        # vertices[2] = lower-left (234°)
        # vertices[3] = lower-right (306°)
        # vertices[4] = upper-right (18°)
    
        # The "top two edges" are:
        # Edge from vertices[1] (upper-left) to vertices[0] (top) - left top edge
        # Edge from vertices[0] (top) to vertices[4] (upper-right) - right top edge
    
        # For each top edge, add a midpoint slightly offset inward (toward center)
        # to create an obtuse angle very close to 180 degrees
    
        # Offset amount: small value to make angle close to 180°
        # If we offset by 'delta' perpendicular to the edge, the angle at the midpoint
        # will be: angle = 180 - 2*arctan(2*delta/edge_length)
        # For angle close to 180°, delta should be small
    
        delta = 1.5  # mm offset inward (small to keep angle close to 180°)
    
        def add_kink_point(p1, p2, offset_inward):
            """Add a midpoint slightly offset inward from the midpoint of edge p1->p2"""
            mx = (p1[0] + p2[0]) / 2
            my = (p1[1] + p2[1]) / 2
    
            # Direction of edge
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            length = math.sqrt(dx*dx + dy*dy)
    
            # Perpendicular (rotated 90° CCW)
            px = -dy / length
            py = dx / length
    
            # Offset toward center (inward) - center is at (0,0)
            # Check which direction is "inward"
            # The inward normal should point toward (0,0)
            # Vector from midpoint to center:
            cx = -mx
            cy = -my
    
            # Dot product with perpendicular to determine sign
            dot = cx * px + cy * py
            if dot < 0:
                px, py = -px, -py
    
            # New midpoint offset inward
            kink_x = mx + offset_inward * px
            kink_y = my + offset_inward * py
    
            return (kink_x, kink_y)
    
        # Top-left edge: vertices[1] -> vertices[0]
        kink_left = add_kink_point(vertices[1], vertices[0], delta)
    
        # Top-right edge: vertices[0] -> vertices[4]
        kink_right = add_kink_point(vertices[0], vertices[4], delta)
    
        # Build the polygon points in order (CCW):
        # Start from vertices[0] (top), go CCW
        # vertices[0] -> kink_right -> vertices[4] -> vertices[3] -> vertices[2] -> vertices[1] -> kink_left -> vertices[0]
    
        # Actually let's go in order: 0, 1, 2, 3, 4 with kinks inserted
        # Order: v0 (top) -> v1 (upper-left) with kink_left between v1 and v0
        # Let me re-think the ordering
    
        # Going CCW: v0 -> v1 -> v2 -> v3 -> v4 -> back to v0
        # Top edges: v0->v1 (top-left edge) and v4->v0 (top-right edge)
    
        # Kink on v0->v1 edge:
        kink_top_left = add_kink_point(vertices[0], vertices[1], delta)
        # Kink on v4->v0 edge:
        kink_top_right = add_kink_point(vertices[4], vertices[0], delta)
    
        # Full polygon points (CCW):
        poly_points = [
            vertices[0],        # top
            kink_top_left,      # kink on top-left edge
            vertices[1],        # upper-left
            vertices[2],        # lower-left
            vertices[3],        # lower-right
            vertices[4],        # upper-right
            kink_top_right,     # kink on top-right edge
        ]
    
        # Verify the angle at kink points is obtuse and close to 180°
        def angle_at_point(p_prev, p_mid, p_next):
            v1 = (p_prev[0] - p_mid[0], p_prev[1] - p_mid[1])
            v2 = (p_next[0] - p_mid[0], p_next[1] - p_mid[1])
            l1 = math.sqrt(v1[0]**2 + v1[1]**2)
            l2 = math.sqrt(v2[0]**2 + v2[1]**2)
            cos_a = (v1[0]*v2[0] + v1[1]*v2[1]) / (l1 * l2)
            cos_a = max(-1, min(1, cos_a))
            return math.degrees(math.acos(cos_a))
    
        angle_left = angle_at_point(vertices[0], kink_top_left, vertices[1])
        angle_right = angle_at_point(vertices[4], kink_top_right, vertices[0])
        print(f"Angle at left kink: {angle_left:.2f}°")
        print(f"Angle at right kink: {angle_right:.2f}°")
    
        # Build the shape using CadQuery
        # Start at first point, draw lines to each subsequent point, close
        wp = cq.Workplane("XY")
    
        # Use moveTo and lineTo to build the polygon
        result = (
            wp
            .moveTo(poly_points[0][0], poly_points[0][1])
            .lineTo(poly_points[1][0], poly_points[1][1])
            .lineTo(poly_points[2][0], poly_points[2][1])
            .lineTo(poly_points[3][0], poly_points[3][1])
            .lineTo(poly_points[4][0], poly_points[4][1])
            .lineTo(poly_points[5][0], poly_points[5][1])
            .lineTo(poly_points[6][0], poly_points[6][1])
            .close()
            .extrude(10)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00039777/gpt_generated.stl')
