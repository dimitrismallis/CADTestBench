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
        rect_width = 60.0
        rect_height = 40.0
        cutout_w = 10.0
        cutout_h = 8.0
        extrude_depth = 3.0
    
        # Create the profile using the Sketch API
        # Main rectangle corners (centered at origin):
        # Bottom-left: (-30, -20), Bottom-right: (30, -20)
        # Top-right: (30, 20), Top-left: (-30, 20)
    
        half_w = rect_width / 2
        half_h = rect_height / 2
    
        # Build the profile as a closed wire using lineTo
        # Start from bottom-left corner after cutout, go clockwise
        # Bottom-left cutout removes the corner from (-30,-20) to (-30+cw, -20+ch)
        # Bottom-right cutout removes the corner from (30-cw,-20) to (30, -20+ch)
    
        cw = cutout_w
        ch = cutout_h
    
        profile = (
            cq.Workplane("XY")
            .moveTo(-half_w + cw, -half_h)          # bottom edge start (after BL cutout)
            .lineTo(half_w - cw, -half_h)            # bottom edge to BR cutout
            .lineTo(half_w - cw, -half_h + ch)       # BR cutout inner vertical
            .lineTo(half_w, -half_h + ch)            # BR cutout inner horizontal
            .lineTo(half_w, half_h)                  # right edge up to top-right
            .lineTo(-half_w, half_h)                 # top edge
            .lineTo(-half_w, -half_h + ch)           # left edge down to BL cutout
            .lineTo(-half_w + cw, -half_h + ch)      # BL cutout inner horizontal
            .lineTo(-half_w + cw, -half_h)           # BL cutout inner vertical (close)
            .close()
            .extrude(extrude_depth)
        )
    
        return profile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00984234/gpt_generated.stl')
