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
        rect_length = 0.051687   # shorter dimension of rectangle
        rect_width = 0.120604    # longer dimension of rectangle
        extrude_height = 0.75
    
        # Trapezoid dimensions
        # Base of trapezoid = rect_length = 0.051687 (attaches to shorter edge of rectangle)
        trap_base = rect_length  # = 0.051687
        trap_top = trap_base * 0.5  # top width (isosceles, smaller)
        trap_height = rect_length * 0.75  # height of trapezoid portion
    
        # Build the combined 2D profile in XY plane
        # Rectangle occupies: x from -rect_length/2 to +rect_length/2, y from 0 to rect_width
        # Trapezoid attaches to the bottom edge (y=0), extending downward (y negative)
    
        # Combined shape vertices (going counterclockwise):
        # Rectangle corners:
        #   Bottom-left:  (-rect_length/2, 0)
        #   Bottom-right: (+rect_length/2, 0)
        #   Top-right:    (+rect_length/2, rect_width)
        #   Top-left:     (-rect_length/2, rect_width)
    
        # Trapezoid (attached at bottom of rectangle, extending downward):
        #   Base: from (-rect_length/2, 0) to (+rect_length/2, 0)  [shared with rectangle bottom]
        #   Top (narrower): from (-trap_top/2, -trap_height) to (+trap_top/2, -trap_height)
    
        rl2 = rect_length / 2
        tt2 = trap_top / 2
    
        # Create the combined profile as a closed wire
        # Points in order (counterclockwise when viewed from +Z):
        pts = [
            (-rl2, 0),                    # bottom-left of rectangle / left base of trapezoid
            (-tt2, -trap_height),         # bottom-left of trapezoid (top of trap, narrower)
            ( tt2, -trap_height),         # bottom-right of trapezoid
            ( rl2, 0),                    # bottom-right of rectangle / right base of trapezoid
            ( rl2, rect_width),           # top-right of rectangle
            (-rl2, rect_width),           # top-left of rectangle
        ]
    
        # Build using CadQuery wire/polyline
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .close()
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670457/gpt_generated.stl')
