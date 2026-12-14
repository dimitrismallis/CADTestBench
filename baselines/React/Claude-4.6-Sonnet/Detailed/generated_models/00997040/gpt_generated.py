import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        rect_length = 0.75
        rect_height = 0.0018
        sq1_side = 0.021
        sq2_side = 0.0192
        extrude_depth = 0.84
    
        # Y coordinates
        y0 = 0.0
        y1 = rect_height                # 0.0018
        y2 = y1 + sq1_side              # 0.0228
        y3 = y2 + sq2_side              # 0.0420
    
        # X coordinates
        x0 = 0.0
        x_center = rect_length / 2.0    # 0.375
        x_right = rect_length           # 0.75
        x_sq1_left = x_right - sq1_side # 0.729
        x_sq2_left = x_right - sq2_side # 0.7308
    
        # Build closed profile as a polygon (step shape)
        # Vertices going counterclockwise:
        # Start at bottom-left of rectangle
        pts = [
            (x0,        y0),   # bottom-left of rectangle
            (x_right,   y0),   # bottom-right of rectangle
            (x_right,   y3),   # top-right of square 2
            (x_sq2_left, y3),  # top-left of square 2
            (x_sq2_left, y2),  # bottom-left of square 2 = top-left of square 1 area
            (x_sq1_left, y2),  # top-left of square 1
            (x_sq1_left, y1),  # bottom-left of square 1
            (x_center,  y1),   # center of rectangle top edge
            (x_center,  y0),   # center of rectangle bottom edge
        ]
    
        # Create the closed profile using polyline and close
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .polyline(pts[1:])
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997040/gpt_generated.stl')
