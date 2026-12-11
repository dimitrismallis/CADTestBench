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
        base_length = 0.9375
        base_width = 1.5
        base_height = 0.375
    
        # L-shape arm dimensions
        arm1_length = 0.234375   # width of vertical arm of L (in X direction)
        arm1_height = 0.328125   # height of horizontal arm of L (in Y direction)
        l_extrude_height = 0.328125  # extrusion height of L-shape upward
    
        # Create base block centered in XY, from Z=0 upward
        base = (
            cq.Workplane("XY")
            .box(base_length, base_width, base_height, centered=(True, True, False))
        )
    
        # L-shape 2D profile coordinates
        # Base rectangle spans: X from -base_length/2 to +base_length/2
        #                        Y from -base_width/2  to +base_width/2
        # L-shape is aligned to one corner: bottom-left corner (-base_length/2, -base_width/2)
    
        x0 = -base_length / 2
        y0 = -base_width / 2
    
        # L-shape perimeter points (the L covers):
        #   Horizontal arm: full length x base_length, height arm1_height (along Y)
        #   Vertical arm:   width arm1_length (along X), full height base_width (along Y)
        # Combined L-shape vertices (counterclockwise):
        pts = [
            (x0,                        y0),                       # bottom-left
            (x0 + base_length,          y0),                       # bottom-right
            (x0 + base_length,          y0 + arm1_height),         # right inner corner
            (x0 + arm1_length,          y0 + arm1_height),         # inner notch
            (x0 + arm1_length,          y0 + base_width),          # top of vertical arm
            (x0,                        y0 + base_width),          # top-left
        ]
    
        # Build L-shape on top of base block
        l_block = (
            cq.Workplane("XY")
            .workplane(offset=base_height)
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .close()
            .extrude(l_extrude_height)
        )
    
        # Combine base and L-block
        result = base.union(l_block)
    
        # Translate vertically by half the base height
        result = result.translate((0, 0, base_height / 2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998012/gpt_generated.stl')
