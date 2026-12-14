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
        # Parameters for the base rectangle
        base_length = 80.0
        base_width = 50.0
        base_height = 15.0
    
        # Parameters for the L-shaped block on top
        l_height = 20.0       # height of the L-shaped extrusion
        l_arm1_w = 20.0       # width of vertical arm of L
        l_arm2_h = 20.0       # height of horizontal arm of L (in Y direction)
    
        # Create the base rectangular block
        base = cq.Workplane("XY").box(base_length, base_width, base_height, centered=(True, True, False))
    
        # Now work on the top face to create the L-shaped sketch
        # The base box goes from -40 to +40 in X, -25 to +25 in Y, 0 to 15 in Z
        # We'll align the L with the corner at (-40, -25) in XY
    
        # L-shape vertices (in local workplane coords, origin at center of top face):
        # The L is aligned with the bottom-left corner of the rectangle
        # Base rect top face center is at (0, 0, 15)
        # Corner at (-40, -25) in world = (-40, -25) in XY
        # In workplane coords (centered on top face): same XY coords
    
        # L-shape: 
        #   Bottom-left corner: (-40, -25)
        #   Goes right by base_length (to +40) along bottom arm (height l_arm2_h=20)
        #   Goes up by base_width (to +25) along left arm (width l_arm1_w=20)
        #   Inner corner at (-40 + l_arm1_w, -25 + l_arm2_h) = (-20, -5)
    
        x0 = -base_length / 2   # -40
        y0 = -base_width / 2    # -25
        x1 = base_length / 2    # +40
        y1 = base_width / 2     # +25
    
        # L-shape points (clockwise or counter-clockwise):
        # Starting from bottom-left, going counter-clockwise:
        # (x0, y0) -> (x1, y0) -> (x1, y0+l_arm2_h) -> (x0+l_arm1_w, y0+l_arm2_h) -> (x0+l_arm1_w, y1) -> (x0, y1) -> close
    
        result = (
            base
            .faces(">Z")
            .workplane()
            .moveTo(x0, y0)
            .lineTo(x1, y0)
            .lineTo(x1, y0 + l_arm2_h)
            .lineTo(x0 + l_arm1_w, y0 + l_arm2_h)
            .lineTo(x0 + l_arm1_w, y1)
            .lineTo(x0, y1)
            .close()
            .extrude(l_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998012/gpt_generated.stl')
