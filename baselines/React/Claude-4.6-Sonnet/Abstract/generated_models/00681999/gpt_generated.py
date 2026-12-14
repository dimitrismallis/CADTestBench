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
        rect_width = 90
        rect_height = 60   # 2/3 of width
    
        # Square cutout: ~1/3 of rectangle size => 30x30
        sq_size = 30
    
        # Rectangle centered at origin:
        # x: -45 to 45, y: -30 to 30
        # Center of top edge: (0, 30)
        # Square cutout: top edge at y=30, centered at x=0
        # So square: x from -15 to 15, y from 0 to 30
    
        half_w = rect_width / 2   # 45
        half_h = rect_height / 2  # 30
        sq_half = sq_size / 2     # 15
    
        # Trace the outline of the shape (rectangle with square notch at top center)
        # Starting from bottom-left, going counter-clockwise (or clockwise - CQ handles it)
        # Points of the profile:
        # Bottom-left: (-45, -30)
        # Bottom-right: (45, -30)
        # Top-right: (45, 30)
        # Top-right of notch: (15, 30)
        # Bottom-right of notch: (15, 0)
        # Bottom-left of notch: (-15, 0)
        # Top-left of notch: (-15, 30)
        # Top-left: (-45, 30)
        # Back to bottom-left: (-45, -30)
    
        result = (
            cq.Workplane("XY")
            .moveTo(-half_w, -half_h)
            .lineTo(half_w, -half_h)
            .lineTo(half_w, half_h)
            .lineTo(sq_half, half_h)
            .lineTo(sq_half, 0)
            .lineTo(-sq_half, 0)
            .lineTo(-sq_half, half_h)
            .lineTo(-half_w, half_h)
            .close()
            .extrude(10)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00681999/gpt_generated.stl')
