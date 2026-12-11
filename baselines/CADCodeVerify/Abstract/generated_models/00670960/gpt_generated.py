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
        # --- Parameters ---
        rect_length = 40.0  # X direction
        rect_width = 36.0   # Y direction (shorter side)
        plate_thickness = 2.0
    
        # Trapezium parameters
        base_length = rect_width * 2 / 3      # ≈ 24 mm
        side_length = base_length / 10        # ≈ 2.4 mm
        base_angle_deg = 45
        base_angle_rad = math.radians(base_angle_deg)
    
        # Calculate the top (shorter) side of the trapezium
        # For isosceles trapezium with base b, sides s, and base angle θ:
        # The height h = s * sin(θ)
        # The top side t = b - 2 * s * cos(θ)
        h = side_length * math.sin(base_angle_rad)
        top_length = base_length - 2 * side_length * math.cos(base_angle_rad)
    
        # Offset for the trapezium center (marginally to the right)
        center_offset = 2.0  # mm to the right
    
        # Rectangle bottom-left at (0,0), top-right at (rect_length, rect_width)
        # Place trapezium so its base is attached to the top edge of the rectangle
        # Center of base is at (rect_length/2 + center_offset, rect_width)
        base_center_x = rect_length / 2 + center_offset
        base_center_y = rect_width
    
        # Trapezium base endpoints
        base_left_x = base_center_x - base_length / 2
        base_right_x = base_center_x + base_length / 2
        base_y = base_center_y
    
        # Trapezium top endpoints (height h above base)
        top_center_x = base_center_x
        top_center_y = base_center_y + h
        top_left_x = top_center_x - top_length / 2
        top_right_x = top_center_x + top_length / 2
        top_y = top_center_y
    
        # --- Sketch construction ---
        # Rectangle vertices (CCW)
        rect_pts = [
            (0, 0),
            (rect_length, 0),
            (rect_length, rect_width),
            (0, rect_width)
        ]
    
        # Trapezium vertices (CCW, starting from left base)
        trap_pts = [
            (base_left_x, base_y),
            (base_right_x, base_y),
            (top_right_x, top_y),
            (top_left_x, top_y)
        ]
    
        s = (
            cq.Sketch()
            .polygon(rect_pts)
            .polygon(trap_pts)
        )
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(plate_thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670960/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670960/gpt_generated.step')
