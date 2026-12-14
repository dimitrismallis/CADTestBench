import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        rect_length = 0.75       # along X
        rect_width = 0.605769    # along Y
        extrude_height = 0.018035
    
        # Trapezoid dimensions
        trap_base = 0.375        # base length (attached to short edge of rectangle)
        trap_leg = 0.028846      # leg length
        trap_angle_deg = 45.0    # base angle
        trap_angle_rad = math.radians(trap_angle_deg)
    
        # Trapezoid geometry
        trap_height = trap_leg * math.sin(trap_angle_rad)   # ~0.02040
        trap_top_half = (trap_base - 2 * trap_leg * math.cos(trap_angle_rad)) / 2  # half of top width
    
        # Rectangle half-dimensions (centered at origin)
        rx = rect_length / 2   # 0.375
        ry = rect_width / 2    # 0.302885
    
        # "Slightly to the right of center" - small positive Y offset for trapezoid center
        trap_offset_y = 0.02
    
        # Trapezoid base runs along x = rx (right short edge of rectangle)
        trap_base_y_min = trap_offset_y - trap_base / 2
        trap_base_y_max = trap_offset_y + trap_base / 2
    
        # Trapezoid top (narrower side) at x = rx + trap_height
        trap_top_y_min = trap_offset_y - trap_top_half
        trap_top_y_max = trap_offset_y + trap_top_half
    
        # Combined profile points (CCW order):
        # Rectangle bottom-left -> bottom-right -> up right edge to trap base bottom
        # -> trapezoid bottom leg -> trapezoid top -> trapezoid top leg -> up right edge to top-right
        # -> rectangle top edge -> left edge back to start
        points = [
            (-rx, -ry),                           # bottom-left rect
            (rx, -ry),                            # bottom-right rect
            (rx, trap_base_y_min),                # bottom of trapezoid base on right edge
            (rx + trap_height, trap_top_y_min),   # bottom of trapezoid top
            (rx + trap_height, trap_top_y_max),   # top of trapezoid top
            (rx, trap_base_y_max),                # top of trapezoid base on right edge
            (rx, ry),                             # top-right rect
            (-rx, ry),                            # top-left rect
        ]
    
        # Build closed polyline and extrude
        result = (
            cq.Workplane("XY")
            .moveTo(points[0][0], points[0][1])
            .lineTo(points[1][0], points[1][1])
            .lineTo(points[2][0], points[2][1])
            .lineTo(points[3][0], points[3][1])
            .lineTo(points[4][0], points[4][1])
            .lineTo(points[5][0], points[5][1])
            .lineTo(points[6][0], points[6][1])
            .lineTo(points[7][0], points[7][1])
            .close()
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670960/gpt_generated.stl')
