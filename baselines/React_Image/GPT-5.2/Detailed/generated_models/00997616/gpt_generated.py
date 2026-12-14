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
        # --- Given dimensions (units treated as mm, but consistent units work) ---
        w = 1.30586
        rect_h = 0.616516
        total_h = 1.25576
        tri_h = total_h - rect_h
    
        cut_base = 0.019678   # along bottom edge
        cut_h = 0.101205      # along side edge
    
        thickness = 0.023051
    
        # --- Construct pentagon profile (rectangle + top isosceles triangle) ---
        # Center rectangle about origin in X, and place bottom at y=0 for easier corner cuts.
        y0 = 0.0
        y1 = rect_h
        y2 = total_h
        xL = -w / 2.0
        xR =  w / 2.0
    
        # Corner cut points:
        # Bottom-left cut removes triangle with vertices:
        # (xL,y0), (xL+cut_base,y0), (xL,y0+cut_h)
        # Bottom-right similarly.
        pts = [
            (xL + cut_base, y0),   # start after left cut on bottom edge
            (xR - cut_base, y0),   # before right cut on bottom edge
            (xR, y0 + cut_h),      # up right side after cut
            (xR, y1),              # top-right of rectangle
            (0.0, y2),             # apex of isosceles triangle
            (xL, y1),              # top-left of rectangle
            (xL, y0 + cut_h),      # down left side after cut
        ]
    
        profile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
        )
    
        solid = profile.extrude(thickness)
    
        # --- Rotate and translate ---
        solid = solid.rotate((0, 0, 0), (0, 0, 1), -90)
    
        # Translate so bounding-box center is at target
        target_center = cq.Vector(0.605354, -0.75, 0.0)
        bb = solid.val().BoundingBox()
        current_center = cq.Vector(
            (bb.xmin + bb.xmax) / 2.0,
            (bb.ymin + bb.ymax) / 2.0,
            (bb.zmin + bb.zmax) / 2.0
        )
        delta = target_center - current_center
        solid = solid.translate((delta.x, delta.y, delta.z))
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997616/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997616/gpt_generated.step')
