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
        # Parallelogram points
        pts = [
            (0.6147, 0),
            (1.500795, 0),
            (0.886095, 0.354438),
            (0, 0.354438)
        ]
        height = 0.425326
    
        # Create parallelogram sketch
        s = (
            cq.Sketch()
            .segment(pts[0], pts[1])
            .segment(pts[1], pts[2])
            .segment(pts[2], pts[3])
            .segment(pts[3], pts[0])
            .assemble()
        )
    
        # Extrude parallelogram
        solid = cq.Workplane("XY").placeSketch(s).extrude(height)
    
        # Find parallelogram bounding box for centering the square
        min_x = min(p[0] for p in pts)
        max_x = max(p[0] for p in pts)
        min_y = min(p[1] for p in pts)
        max_y = max(p[1] for p in pts)
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2
    
        # Square dimensions
        sq_w = 0.306589
        sq_h = 0.25874
    
        # Center of square relative to parallelogram
        sq_center_x = center_x
        sq_center_y = center_y
    
        # Cut square hole through the solid
        result = (
            solid
            .faces(">Z")
            .workplane(centerOption="ProjectedOrigin")
            .center(sq_center_x, sq_center_y)
            .rect(sq_w, sq_h)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00039365/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00039365/gpt_generated.step')
