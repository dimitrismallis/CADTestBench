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
        # Target overall extents (units)
        target_len_x = 1.5
        target_len_y = 0.73113
        depth = 0.00472
    
        # Start with an obtuse, scalene triangle with an apex generally upward.
        # We'll later center it and scale it to hit exact X/Y extents.
        pts = [
            (-0.75, -0.35),  # A
            ( 0.78, -0.28),  # B (asymmetric)
            ( 0.20,  0.42),  # C (apex upward)
        ]
    
        # Center by centroid
        cx = sum(p[0] for p in pts) / 3.0
        cy = sum(p[1] for p in pts) / 3.0
        pts = [(x - cx, y - cy) for (x, y) in pts]
    
        # Compute current bounding box extents
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        cur_len_x = max(xs) - min(xs)
        cur_len_y = max(ys) - min(ys)
    
        # Scale independently in X and Y so final bbox matches requested length/width
        sx = target_len_x / cur_len_x if cur_len_x != 0 else 1.0
        sy = target_len_y / cur_len_y if cur_len_y != 0 else 1.0
        pts = [(x * sx, y * sy) for (x, y) in pts]
    
        A, B, C = pts
    
        result = (
            cq.Workplane("XY")
            .moveTo(*A)
            .lineTo(*B)
            .lineTo(*C)
            .close()
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00005721/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00005721/gpt_generated.step')
