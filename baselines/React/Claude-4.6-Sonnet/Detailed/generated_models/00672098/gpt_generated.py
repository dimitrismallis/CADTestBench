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
        # Dimensions
        outer_length = 0.337772  # X direction
        outer_width = 0.75       # Y direction
        height = 0.021792        # Z extrusion height
        margin = 0.01816         # margin on sides and top (or bottom for U-shape)
    
        # For a U-shape (opening at top):
        # - Left arm width: margin
        # - Right arm width: margin
        # - Bottom thickness: margin
        # - Inner cutout: (outer_length - 2*margin) wide, (outer_width - margin) tall
        #   positioned from bottom margin upward, open at top
    
        # Inner cutout dimensions
        inner_length = outer_length - 2 * margin  # width of cutout
        inner_width = outer_width - margin         # height of cutout (open at top)
    
        # Create the U-shape as a 2D sketch on XY plane
        # Outer rectangle centered at origin
        # Inner rectangle: same center X, but shifted upward by margin/2
        # (since outer is centered, inner cutout goes from -outer_width/2 + margin to +outer_width/2)
    
        # Using the Sketch API
        # Outer rectangle centered at (0,0)
        # Inner cutout: centered at (0, margin/2) with dimensions inner_length x inner_width
    
        inner_center_y = (outer_width / 2 - inner_width / 2)  # shift up so bottom of inner aligns with margin
        # inner bottom = -outer_width/2 + margin
        # inner top = outer_width/2 (open at top)
        # inner center y = (-outer_width/2 + margin + outer_width/2) / 2 = margin/2
        inner_center_y = margin / 2
    
        result = (
            cq.Workplane("XY")
            .rect(outer_length, outer_width)
            .extrude(height)
        )
    
        # Now cut the inner rectangle to form U shape
        # The cutout is centered at (0, inner_center_y) in XY plane
        # It spans from bottom of outer + margin to top of outer
        cutout = (
            cq.Workplane("XY")
            .center(0, inner_center_y)
            .rect(inner_length, inner_width)
            .extrude(height)
        )
    
        result = result.cut(cutout)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00672098/gpt_generated.stl')
