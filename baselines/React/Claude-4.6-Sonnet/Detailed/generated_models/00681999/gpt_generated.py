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
        # Rectangle dimensions
        rect_width = 0.75
        rect_height = 0.5
    
        # Square cutout dimensions
        cut_size = 0.25
    
        # The rectangle is centered at origin:
        # x: -0.375 to 0.375
        # y: -0.25 to 0.25
    
        # Cutout: top edge at y=0.25 (top of rectangle), centered horizontally
        # Cutout extends from y=0.25 down to y=0.0 (center of rectangle)
        # x: -0.125 to 0.125
    
        # Draw the profile as a closed polygon (L-shape / U-shape)
        # Going clockwise from bottom-left corner:
        # The shape is the rectangle minus the top-center square
    
        # Vertices of the profile (counter-clockwise):
        # Bottom-left: (-0.375, -0.25)
        # Bottom-right: (0.375, -0.25)
        # Top-right: (0.375, 0.25)
        # Top-right of cutout: (0.125, 0.25)
        # Bottom-right of cutout: (0.125, 0.0)
        # Bottom-left of cutout: (-0.125, 0.0)
        # Top-left of cutout: (-0.125, 0.25)
        # Top-left: (-0.375, 0.25)
        # Back to start
    
        hw = rect_width / 2   # 0.375
        hh = rect_height / 2  # 0.25
        cs = cut_size / 2     # 0.125
    
        profile = (
            cq.Workplane("XY")
            .moveTo(-hw, -hh)
            .lineTo(hw, -hh)
            .lineTo(hw, hh)
            .lineTo(cs, hh)
            .lineTo(cs, 0)
            .lineTo(-cs, 0)
            .lineTo(-cs, hh)
            .lineTo(-hw, hh)
            .close()
            .extrude(0.25)
        )
    
        return profile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00681999/gpt_generated.stl')
