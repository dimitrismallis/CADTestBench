import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define the mountain profile with three triangles sharing a common base
    
        # Center equilateral triangle parameters
        center_base = 40  # base width of center triangle
        center_half = center_base / 2  # = 20
        center_height = center_base * math.sqrt(3) / 2  # ≈ 34.64
    
        # Left scalene triangle (acute-angled)
        # Base from x=-50 to x=-20, peak at a position that makes it acute scalene
        left_base_left = -50
        left_base_right = -center_half  # = -20
        left_peak_x = -38  # offset peak to make it scalene
        left_peak_y = 22   # height less than center
    
        # Right scalene triangle (acute-angled)
        # Base from x=20 to x=50, peak at a position that makes it acute scalene
        right_base_left = center_half   # = 20
        right_base_right = 50
        right_peak_x = 35   # offset peak to make it scalene
        right_peak_y = 25   # height less than center
    
        # Define the outline polygon points (counterclockwise from bottom-left)
        # The profile goes around the mountain range silhouette
        points = [
            (left_base_left, 0),      # bottom-left corner
            (left_peak_x, left_peak_y),  # left mountain peak
            (left_base_right, 0),     # valley between left and center mountains
            (0, center_height),       # center mountain peak (equilateral)
            (right_base_left, 0),     # valley between center and right mountains
            (right_peak_x, right_peak_y),  # right mountain peak
            (right_base_right, 0),    # bottom-right corner
        ]
    
        # Extrusion depth
        extrude_depth = 30  # mm
    
        # Create the 2D profile as a closed polygon and extrude it
        result = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00671898/gpt_generated.stl')
