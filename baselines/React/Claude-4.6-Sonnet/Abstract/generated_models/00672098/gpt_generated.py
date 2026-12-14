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
        # U-shape parameters
        outer_width = 40.0
        outer_height = 50.0
        wall_thickness = 10.0
        extrude_depth = 8.0
    
        # Inner cutout dimensions
        inner_width = outer_width - 2 * wall_thickness   # 20.0
        inner_height = outer_height - wall_thickness      # 40.0 (open at top)
    
        # Draw the U profile as a closed wire
        # Coordinates (centered at origin in XY plane):
        # The U opens upward (+Y direction)
        # Outer corners: bottom-left, top-left, top-right, bottom-right
        # Inner corners: inner-top-left, inner-bottom-left, inner-bottom-right, inner-top-right
    
        half_ow = outer_width / 2.0   # 20
        half_iw = inner_width / 2.0   # 10
    
        result = (
            cq.Workplane("XY")
            .moveTo(-half_ow, -outer_height / 2)          # bottom-left outer
            .lineTo(-half_ow,  outer_height / 2)          # top-left outer
            .lineTo(-half_iw,  outer_height / 2)          # top-left inner
            .lineTo(-half_iw, -outer_height / 2 + wall_thickness)  # inner bottom-left
            .lineTo( half_iw, -outer_height / 2 + wall_thickness)  # inner bottom-right
            .lineTo( half_iw,  outer_height / 2)          # top-right inner
            .lineTo( half_ow,  outer_height / 2)          # top-right outer
            .lineTo( half_ow, -outer_height / 2)          # bottom-right outer
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00672098/gpt_generated.stl')
