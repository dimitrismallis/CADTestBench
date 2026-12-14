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
        base_length = 60
        base_width = 40
        base_height = 10
    
        l_leg_length = 30
        l_leg_width = 20
        l_thickness = 10
        l_height = 20
    
        # 1. Base rectangle
        base = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
        )
    
        # 2. L-shaped block on top, aligned with lower left corner (-X, -Y)
        # L-shape as a closed polyline
        # Start at (0,0), go right, up, left, up, left, down, right, down, close
        pts = [
            (0, 0),
            (l_leg_length, 0),
            (l_leg_length, l_thickness),
            (l_thickness, l_thickness),
            (l_thickness, l_leg_width),
            (0, l_leg_width),
            (0, 0)
        ]
    
        # Offset to align L-shape with lower left corner of base
        l_offset_x = -base_length / 2
        l_offset_y = -base_width / 2
    
        l_block = (
            base
            .faces(">Z")
            .workplane(centerOption="ProjectedOrigin")
            .center(l_offset_x, l_offset_y)
            .polyline(pts)
            .close()
            .extrude(l_height)
        )
    
        return l_block
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998012/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998012/gpt_generated.step')
