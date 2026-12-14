import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        width = 0.333333    # extrusion depth
        height = 0.083333   # thickness of bracket arms
        length = 0.666667   # = 0.75 - height
    
        total_height = length + height  # 0.75 - the full vertical extent of L
    
        # Create L-shaped profile on XY plane
        # The L shape:
        # - Vertical arm: from x=0 to x=height, from y=0 to y=total_height
        # - Horizontal arm: from x=0 to x=length, from y=0 to y=height
        # Combined as a polygon
    
        # Define the L-shape vertices (counter-clockwise)
        pts = [
            (0, 0),
            (length, 0),          # bottom right of horizontal arm
            (length, height),     # top right of horizontal arm
            (height, height),     # inner corner
            (height, total_height),  # top of vertical arm
            (0, total_height),    # top left of vertical arm
        ]
    
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .close()
            .extrude(width)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00996329/gpt_generated.stl')
