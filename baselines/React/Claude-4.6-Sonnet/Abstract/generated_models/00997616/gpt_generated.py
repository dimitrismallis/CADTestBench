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
        rect_width = 60    # longer edge (horizontal)
        rect_height = 40   # shorter edge (vertical)
        tri_height = 20    # height of the isosceles triangle on top
        cut_size = 8       # size of corner triangle cutouts
        extrude_depth = 4  # small extrusion amount
    
        # Half-width for convenience
        hw = rect_width / 2  # 30
    
        # Define the polygon vertices (going counterclockwise):
        # Starting from bottom-left area, going around
        # Bottom edge with corner cutouts:
        #   Bottom-left cutout: removes triangle at (-hw, 0) corner
        #     -> path goes from (-hw, cut_size) diagonally to (-hw+cut_size, 0)
        #   Bottom-right cutout: removes triangle at (hw, 0) corner
        #     -> path goes from (hw-cut_size, 0) diagonally to (hw, cut_size)
    
        # Rectangle top is at y = rect_height
        # Triangle apex is at (0, rect_height + tri_height)
    
        points = [
            (-hw, cut_size),              # left side, above bottom-left cutout
            (-hw, rect_height),           # top-left of rectangle
            (0, rect_height + tri_height),# apex of triangle
            (hw, rect_height),            # top-right of rectangle
            (hw, cut_size),               # right side, above bottom-right cutout
            (hw - cut_size, 0),           # bottom-right, after cutout
            (-hw + cut_size, 0),          # bottom-left, before cutout
        ]
    
        # Build the shape using a closed wire from these points
        # Use the Workplane lineTo approach
        result = (
            cq.Workplane("XY")
            .moveTo(points[0][0], points[0][1])
            .lineTo(points[1][0], points[1][1])
            .lineTo(points[2][0], points[2][1])
            .lineTo(points[3][0], points[3][1])
            .lineTo(points[4][0], points[4][1])
            .lineTo(points[5][0], points[5][1])
            .lineTo(points[6][0], points[6][1])
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997616/gpt_generated.stl')
