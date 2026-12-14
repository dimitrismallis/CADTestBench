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
        col_width = 10       # width of each upright column (twice the horizontal thickness)
        h_thick = 5          # thickness of horizontal section (half of col_width)
        total_width = 60     # total width of the table
        col_height = 30      # height of the upright columns above the horizontal section
        depth = 40           # extrusion depth (into the page)
        hole_radius = 5      # radius of the circular hole
    
        # Total height of the U-shape
        total_height = col_height + h_thick
    
        # Half-width
        hw = total_width / 2  # 30
    
        # U-shape profile points (in XY plane, counterclockwise)
        # The horizontal section is at the bottom (y=0 to y=h_thick)
        # The columns go from y=0 to y=total_height on each side
        pts = [
            (-hw, 0),                          # bottom-left outer
            (hw, 0),                           # bottom-right outer
            (hw, total_height),                # top-right outer
            (hw - col_width, total_height),    # top-right inner
            (hw - col_width, h_thick),         # inner-right bottom of column
            (-(hw - col_width), h_thick),      # inner-left bottom of column
            (-(hw - col_width), total_height), # top-left inner
            (-hw, total_height),               # top-left outer
        ]
    
        # Build the U-shape using the Fluent API
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .lineTo(pts[6][0], pts[6][1])
            .lineTo(pts[7][0], pts[7][1])
            .close()
            .extrude(depth)
        )
    
        # Add a circular hole through the horizontal surface (the bottom flat part)
        # The horizontal surface is the face at y=0 (bottom face, normal pointing in -Y direction)
        # We need to select the bottom face of the horizontal section
        # The hole center is at (0, 0) on the bottom face, going through in Y direction
        # 
        # The bottom face of the horizontal section has normal in -Y direction (facing down)
        # Select face with minimum Y (the bottom face)
        result = (
            result
            .faces("<Y")
            .workplane()
            .hole(hole_radius * 2)  # hole takes diameter
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00996001/gpt_generated.stl')
