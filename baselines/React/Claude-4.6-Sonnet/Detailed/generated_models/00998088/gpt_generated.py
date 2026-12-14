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
        # Main dimensions
        L = 1.5
        W = 0.413793
        H = 0.031034
    
        # Cutout dimensions
        cut_L = (L - 1.28276) / 2  # = 0.10862
        cut_W = W - 0.31034         # = 0.103453
        fillet_r = 0.025
    
        # Create main rectangular box centered at origin in XY, starting at Z=0
        main = cq.Workplane("XY").box(L, W, H, centered=(True, True, False))
    
        # Main rectangle spans: X: [-L/2, L/2], Y: [-W/2, W/2], Z: [0, H]
        # Cutouts are placed symmetrically at left and right ends
        # aligned with the bottom edge (Y = -W/2)
    
        # Left cutout: flush with left edge (X=-L/2) and bottom edge (Y=-W/2)
        # Right cutout: flush with right edge (X=L/2) and top edge (Y=W/2)
        # This gives rotational symmetry about center
    
        left_cx = -L/2 + cut_L/2
        left_cy = -W/2 + cut_W/2
    
        right_cx = L/2 - cut_L/2
        right_cy = W/2 - cut_W/2
    
        # For the left cutout:
        # Outer corners (no fillet): bottom-left and top-left (touching outer edges)
        # Inner corners (fillet): bottom-right and top-right
    
        # For the right cutout (mirror):
        # Outer corners (no fillet): bottom-right and top-right
        # Inner corners (fillet): bottom-left and top-left
    
        def make_rounded_cutout(cx, cy, cl, cw, r, fillet_right=True):
            """
            Create a rectangular wire with fillets on two corners along the longer edge.
            fillet_right=True: fillet the right two corners
            fillet_right=False: fillet the left two corners
            """
            x0 = cx - cl/2  # left x
            x1 = cx + cl/2  # right x
            y0 = cy - cw/2  # bottom y
            y1 = cy + cw/2  # top y
    
            if fillet_right:
                # Fillet bottom-right (x1, y0) and top-right (x1, y1)
                # Draw CCW: start at bottom-left (x0, y0)
                # bottom edge: (x0,y0) -> (x1-r, y0)
                # arc bottom-right: center (x1-r, y0+r), from (x1-r,y0) to (x1, y0+r)
                # right edge: (x1, y0+r) -> (x1, y1-r)
                # arc top-right: center (x1-r, y1-r), from (x1, y1-r) to (x1-r, y1)
                # top edge: (x1-r, y1) -> (x0, y1)
                # left edge: (x0, y1) -> (x0, y0)
                wire = (
                    cq.Workplane("XY")
                    .moveTo(x0, y0)
                    .lineTo(x1 - r, y0)
                    .threePointArc((x1, y0 + r), (x1 - r, y0 + 2*r))
                    # Hmm, threePointArc needs midpoint and endpoint
                    # Let me use radiusArc instead
                )
            return None
    
        # Better approach: use Sketch API with vertices fillet
        # Create cutout as a sketch, fillet specific vertices
    
        def make_cutout_sketch_left(cx, cy, cl, cw, r):
            """Left cutout: fillet the right two corners (inner corners)"""
            # Using Sketch API
            # We'll create the rect and then fillet only the inner vertices
            # The inner vertices are those with x = cx + cl/2
    
            s = (
                cq.Sketch()
                .push([(cx, cy)])
                .rect(cl, cw)
            )
            # Select vertices on the right side (inner side for left cutout)
            # and fillet them
            # We need to fillet vertices at (cx+cl/2, cy+cw/2) and (cx+cl/2, cy-cw/2)
            s = s.reset().vertices(">X").fillet(r)
            return s
    
        def make_cutout_sketch_right(cx, cy, cl, cw, r):
            """Right cutout: fillet the left two corners (inner corners)"""
            s = (
                cq.Sketch()
                .push([(cx, cy)])
                .rect(cl, cw)
            )
            s = s.reset().vertices("<X").fillet(r)
            return s
    
        # Create left cutout sketch
        s_left = make_cutout_sketch_left(left_cx, left_cy, cut_L, cut_W, fillet_r)
    
        # Create right cutout sketch  
        s_right = make_cutout_sketch_right(right_cx, right_cy, cut_L, cut_W, fillet_r)
    
        # Apply cutouts to main body
        result = (
            main
            .faces(">Z").workplane()
            .placeSketch(s_left)
            .cutBlind(-H)
        )
    
        result = (
            result
            .faces(">Z").workplane()
            .placeSketch(s_right)
            .cutBlind(-H)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00998088/gpt_generated.stl')
