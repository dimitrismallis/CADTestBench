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
        rect_w = 220.0   # length of rectangle (X direction)
        rect_h = 100.0   # width of rectangle (Y direction)
        corner_cut = 18.0  # leg of the right-angle triangle cut at each corner
        slab_thickness = 8.0  # extrusion of octagonal surface
    
        hex_radius = 30.0   # circumradius of hexagon (vertex to center)
        hex_height = 80.0   # height of hexagonal columns (legs)
    
        # Offset from center to place hexagons symmetrically on opposite ends
        hex_offset_x = rect_w / 2 - hex_radius - 5  # near each end
    
        # --- Step 1: Create octagonal surface ---
        # Start with rectangle, cut corners
        # Rectangle corners at (±rect_w/2, ±rect_h/2)
        # Cut right-angle triangles with legs = corner_cut from each corner
    
        # Build the octagon profile as a closed wire
        # Going around the rectangle, cutting each corner:
        # Bottom-left corner: from (-rect_w/2 + corner_cut, -rect_h/2) to (-rect_w/2, -rect_h/2 + corner_cut)
        # etc.
    
        hw = rect_w / 2
        hh = rect_h / 2
        c = corner_cut
    
        # Octagon vertices (clockwise from bottom-left going right)
        pts = [
            (-hw + c, -hh),      # bottom edge left start
            ( hw - c, -hh),      # bottom edge right end
            ( hw,     -hh + c),  # right edge bottom start
            ( hw,      hh - c),  # right edge top end
            ( hw - c,  hh),      # top edge right start
            (-hw + c,  hh),      # top edge left end
            (-hw,      hh - c),  # left edge top start
            (-hw,     -hh + c),  # left edge bottom end
        ]
    
        # Create the octagonal slab
        octa_sketch = cq.Workplane("XY").sketch()
        # Use polygon approach via polyline
        octa_slab = (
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
            .extrude(slab_thickness)
        )
    
        # --- Step 2: Create hexagonal legs ---
        # Place hexagons on the bottom face (Z=0 plane, since extrude goes up)
        # For "inverted desk", legs protrude downward from the slab
        # Hexagons centered at (±hex_offset_x, 0) on the bottom face (Z=0)
    
        # Create left hexagon leg
        hex_left = (
            cq.Workplane("XY")
            .center(-hex_offset_x, 0)
            .polygon(6, hex_radius * 2)  # polygon takes diameter
            .extrude(-hex_height)  # extrude downward (negative Z)
        )
    
        # Create right hexagon leg
        hex_right = (
            cq.Workplane("XY")
            .center(hex_offset_x, 0)
            .polygon(6, hex_radius * 2)
            .extrude(-hex_height)
        )
    
        # Combine all parts
        result = octa_slab.union(hex_left).union(hex_right)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998698/gpt_generated.stl')
