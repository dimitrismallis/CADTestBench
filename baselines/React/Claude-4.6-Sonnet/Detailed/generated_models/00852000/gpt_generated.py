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
        outer_size = 0.830095
        outer_height = 0.1703531
    
        inner_size = 0.676879
        inner_depth = 0.105467
    
        center_circle_dia = 0.327945
        center_circle_height = 0.105467
    
        corner_circle_dia = 0.25606
        corner_circle_height = 0.094448
    
        # Step 1: Create the main square box
        result = cq.Workplane("XY").box(outer_size, outer_size, outer_height, centered=(True, True, False))
    
        # Step 2: Hollow out the inside - cut a smaller square pocket from the top
        # The pocket goes from the top downward to depth inner_depth
        # So the pocket bottom is at z = outer_height - inner_depth
        result = (
            result
            .faces(">Z").workplane()
            .rect(inner_size, inner_size)
            .cutBlind(inner_depth)
        )
    
        # Step 3: Create a small cylinder at the bottom center
        # "centered at the bottom" - cylinder sits at z=0, extends up to inner_depth
        center_cyl = (
            cq.Workplane("XY")
            .circle(center_circle_dia / 2)
            .extrude(center_circle_height)
        )
        result = result.union(center_cyl)
    
        # Step 4: Create four corner circles on top of the square
        # They sit on top of the main box (at z = outer_height) and extend upward
        # Position them symmetrically near the corners
        # The outer square half-size = outer_size/2 = 0.415048
        # Place corner circles so they're near corners but centered on the wall area
        # Wall center position: (outer_size/2 + inner_size/2) / 2 from center
        # = (0.415048 + 0.338440) / 2 = 0.376744 - but that's too far
        # Let's place them at a position that makes sense visually near corners
        # Try placing at ±(inner_size/2 * 0.8) or similar
    
        # A reasonable corner position: place circles so they sit on the solid walls
        # near the corners. Let's use offset = inner_size/2 * 0.85
        corner_offset = inner_size / 2 * 0.85  # approximately 0.2877
    
        corner_positions = [
            (corner_offset, corner_offset),
            (-corner_offset, corner_offset),
            (-corner_offset, -corner_offset),
            (corner_offset, -corner_offset),
        ]
    
        for (cx, cy) in corner_positions:
            corner_cyl = (
                cq.Workplane("XY")
                .workplane(offset=outer_height)
                .center(cx, cy)
                .circle(corner_circle_dia / 2)
                .extrude(corner_circle_height)
            )
            result = result.union(corner_cyl)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00852000/gpt_generated.stl')
