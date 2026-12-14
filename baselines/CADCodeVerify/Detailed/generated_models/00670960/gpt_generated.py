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
        rect_length = 0.75
        rect_width = 0.605769
        thickness = 0.018035
    
        # Trapezium parameters
        base_length = 0.375  # base of trapezium (attached to rectangle)
        side_length = 0.028846  # length of each angled side
        base_angle_deg = 45  # base angle in degrees
    
        # Calculate the top length and height of the trapezium
        # The two non-parallel sides are equal (isosceles)
        # Let h = height, b1 = base_length, b2 = top_length, s = side_length, theta = base_angle
        # From geometry:
        # The two base angles are theta, so the top two angles are 180-2*theta
        # The offset from base to top along x is dx = s * cos(theta)
        # The height is h = s * sin(theta)
        theta_rad = math.radians(base_angle_deg)
        h = side_length * math.sin(theta_rad)
        dx = side_length * math.cos(theta_rad)
        top_length = base_length - 2 * dx
    
        # Rectangle is centered at (0,0)
        # Place the base of the trapezium along the top edge of the rectangle (y = rect_width/2)
        # Offset the center of the trapezium slightly to the right (say, by 0.05 units)
        offset_x = 0.05
    
        # Trapezium base center
        base_cx = offset_x
        base_cy = rect_width / 2
    
        # Trapezium points (clockwise from left base)
        # Left base point
        p0 = (base_cx - base_length/2, base_cy)
        # Right base point
        p1 = (base_cx + base_length/2, base_cy)
        # Right top point
        p2 = (base_cx + top_length/2, base_cy + h)
        # Left top point
        p3 = (base_cx - top_length/2, base_cy + h)
    
        # Start with rectangle
        plate = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(thickness)
        )
    
        # Sketch the trapezium on the same plane, then extrude and union
        trapezium = (
            cq.Workplane("XY")
            .moveTo(*p0)
            .lineTo(*p1)
            .lineTo(*p2)
            .lineTo(*p3)
            .close()
            .extrude(thickness)
        )
    
        # Union the two solids
        result = plate.union(trapezium)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670960/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670960/gpt_generated.step')
