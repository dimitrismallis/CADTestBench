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
        square_size = 100
        groove_width = square_size / 5  # 20mm
        thickness = 20
    
        # Main square body
        base = cq.Workplane("XY").rect(square_size, square_size).extrude(thickness)
    
        # Left groove rectangle (attached to left side)
        left_groove = (
            cq.Workplane("XY")
            .center(-square_size/2 - groove_width/2, 0)
            .rect(groove_width, square_size)
            .extrude(-thickness)
        )
    
        # Right groove rectangle (attached to right side)
        right_groove = (
            cq.Workplane("XY")
            .center(square_size/2 + groove_width/2, 0)
            .rect(groove_width, square_size)
            .extrude(-thickness)
        )
    
        # Combine all parts
        result = base.union(left_groove).union(right_groove)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520130/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520130/gpt_generated.step')
