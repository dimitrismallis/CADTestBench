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
        # Rectangle dimensions (length and width close to each other)
        rect_length = 100.0   # along X
        rect_width  = 90.0    # along Y (shorter side)
    
        # Trapezoid parameters
        # Base ≈ 2/3 of shorter side (rect_width = 90)
        trap_base   = (2.0/3.0) * rect_width   # ≈ 60mm
        # Side length ≈ 1/10 of base
        trap_side   = trap_base / 10.0          # 6mm
        # Base angle ≈ 45 degrees
        trap_angle  = 45.0  # degrees
        trap_angle_rad = math.radians(trap_angle)
    
        # Height and horizontal extent of the angled sides
        trap_height = trap_side * math.sin(trap_angle_rad)   # ≈ 4.24mm
        trap_horiz  = trap_side * math.cos(trap_angle_rad)   # ≈ 4.24mm
    
        # Top width of trapezoid
        trap_top = trap_base - 2.0 * trap_horiz              # ≈ 51.5mm
    
        # Extrusion thickness (small amount)
        thickness = 3.0
    
        # Rectangle corners (centered at origin)
        rx = rect_length / 2.0   # 50
        ry = rect_width  / 2.0   # 45
    
        # Trapezoid attached to the LEFT shorter edge (x = -rx)
        # Center of trapezoid is "marginally to the right" of center of shorter edge
        # "Right" in the context of looking at the left edge from outside means +Y direction
        offset_y = 3.0  # small offset to the right (positive Y)
    
        # Trapezoid base runs along x = -rx, centered at y = offset_y
        # Base: from (-rx, offset_y - trap_base/2) to (-rx, offset_y + trap_base/2)
        trap_base_y_lo = offset_y - trap_base / 2.0   # ≈ 3 - 30 = -27
        trap_base_y_hi = offset_y + trap_base / 2.0   # ≈ 3 + 30 = 33
    
        # Trapezoid top (extends to the left, i.e., x = -rx - trap_height)
        trap_top_x = -rx - trap_height                 # ≈ -50 - 4.24 = -54.24
        trap_top_y_lo = offset_y - trap_top / 2.0      # ≈ 3 - 25.76 = -22.76
        trap_top_y_hi = offset_y + trap_top / 2.0      # ≈ 3 + 25.76 = 28.76
    
        # Now draw the combined outline as a closed polygon
        # Starting from bottom-right corner of rectangle, going clockwise:
        # (rx, -ry) -> (rx, ry) -> (-rx, ry) -> 
        # then along left edge: (-rx, ry) down to (-rx, trap_base_y_hi)
        # then trapezoid: up-left to (trap_top_x, trap_top_y_hi)
        #                 across top to (trap_top_x, trap_top_y_lo)
        #                 down-right to (-rx, trap_base_y_lo)
        # then continue down left edge: (-rx, trap_base_y_lo) to (-rx, -ry)
        # then bottom: (-rx, -ry) to (rx, -ry)
    
        points = [
            (rx,         -ry),           # bottom-right
            (rx,          ry),           # top-right
            (-rx,         ry),           # top-left
            (-rx,         trap_base_y_hi),  # left edge, top of trapezoid base
            (trap_top_x,  trap_top_y_hi),   # trapezoid top-left
            (trap_top_x,  trap_top_y_lo),   # trapezoid top-right (bottom of top edge)
            (-rx,         trap_base_y_lo),  # left edge, bottom of trapezoid base
            (-rx,        -ry),           # bottom-left
        ]
    
        # Build the closed wire using lineTo
        wp = cq.Workplane("XY")
    
        # Start at first point
        wire = (
            wp
            .moveTo(points[0][0], points[0][1])
            .lineTo(points[1][0], points[1][1])
            .lineTo(points[2][0], points[2][1])
            .lineTo(points[3][0], points[3][1])
            .lineTo(points[4][0], points[4][1])
            .lineTo(points[5][0], points[5][1])
            .lineTo(points[6][0], points[6][1])
            .lineTo(points[7][0], points[7][1])
            .close()
            .extrude(thickness)
        )
    
        return wire
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670960/gpt_generated.stl')
