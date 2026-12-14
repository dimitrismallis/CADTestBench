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
        rect_length = 80.0   # long dimension
        rect_width  = 30.0   # short dimension
        plate_height = 4.0   # small extrusion height
    
        sq_size = 10.0       # square cutout side length
        corner_radius = 2.0  # fillet radius for square cutouts
        cut_depth = plate_height  # cut all the way through
    
        # Step 1: Create the base rectangular plate
        plate = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(plate_height)
        )
    
        # The rectangle is centered at origin.
        # Corners along the longer edge (Y = +rect_width/2 side):
        #   Left corner:  x = -rect_length/2, y = +rect_width/2
        #   Right corner: x = +rect_length/2, y = +rect_width/2
    
        # Step 2: Create square cutouts at two corners on the top long edge
        # We'll work on the top face (>Z) and cut squares at the two corners
    
        # Corner 1: top-left corner (negative X, positive Y)
        # Center of the square cutout is offset inward by sq_size/2 from each edge
        cx1 = -rect_length / 2 + sq_size / 2
        cy1 =  rect_width  / 2 - sq_size / 2
    
        # Corner 2: top-right corner (positive X, positive Y)
        cx2 =  rect_length / 2 - sq_size / 2
        cy2 =  rect_width  / 2 - sq_size / 2
    
        # Cut the two square pockets using the Sketch API for rounded corners
        result = (
            plate
            .faces(">Z")
            .workplane()
            # --- Cutout 1 ---
            .center(cx1, cy1)
            .rect(sq_size, sq_size)
            .cutBlind(-cut_depth)
            # --- Cutout 2 ---
            .faces(">Z")
            .workplane()
            .center(cx2, cy2)
            .rect(sq_size, sq_size)
            .cutBlind(-cut_depth)
        )
    
        # Now fillet the vertical edges of the cutouts (the 4 vertical edges of each pocket)
        # We'll fillet all edges that are parallel to Z and inside the cutouts
        # Use edge selection: edges parallel to Z that are NOT on the outer boundary
        # A simpler approach: fillet all |Z edges with small radius
        # The outer box also has |Z edges, so we need to be selective.
        # Let's use a different approach: fillet only the inner cutout edges.
        # We'll select edges by their position.
    
        # Actually, let's redo using Sketch API with built-in fillets for cleaner result
        # Rebuild from scratch with sketch-based rounded square cutouts
    
        # Parameters (same as above)
        plate2 = (
            cq.Workplane("XY")
            .rect(rect_length, rect_width)
            .extrude(plate_height)
        )
    
        # Use cq.Sketch for rounded square cutouts
        def rounded_square_sketch(cx, cy, size, r):
            """Create a rounded square sketch centered at (cx, cy)."""
            s = (
                cq.Sketch()
                .push([(cx, cy)])
                .rect(size, size)
                .reset()
                .vertices()
                .fillet(r)
            )
            return s
    
        s1 = rounded_square_sketch(cx1, cy1, sq_size, corner_radius)
        s2 = rounded_square_sketch(cx2, cy2, sq_size, corner_radius)
    
        result = (
            plate2
            .faces(">Z")
            .workplane()
            .placeSketch(s1)
            .cutBlind(cut_depth)
            .faces(">Z")
            .workplane()
            .placeSketch(s2)
            .cutBlind(cut_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00998088/gpt_generated.stl')
