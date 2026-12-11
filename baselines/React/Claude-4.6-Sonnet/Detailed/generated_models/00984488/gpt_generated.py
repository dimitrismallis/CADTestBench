import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        side = 0.86802
        half = side / 2.0       # 0.43401
        radius = half            # semi-circle radius = half of diameter = half of side
        extrude_h = 0.152284
    
        # The profile: square bottom + semicircle on top
        # Square corners: bottom-left (-half, -half), bottom-right (half, -half),
        #                 top-right (half, half), top-left (-half, half)
        # Semicircle: from (half, half) arc through (0, half + radius) to (-half, half)
    
        result = (
            cq.Workplane("XY")
            .moveTo(-half, -half)
            .lineTo(half, -half)
            .lineTo(half, half)
            .threePointArc((0, half + radius), (-half, half))
            .lineTo(-half, -half)
            .close()
            .extrude(extrude_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00984488/gpt_generated.stl')
