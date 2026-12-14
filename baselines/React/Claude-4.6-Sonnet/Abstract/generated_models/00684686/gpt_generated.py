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
        # Main plate dimensions
        plate_length = 100.0  # X direction
        plate_width = 60.0    # Y direction
        plate_height = 5.0    # Z (extrusion depth)
    
        # Inner rectangle dimensions (~1/4 the area of the plate)
        # Plate area = 100 * 60 = 6000, so inner area ~ 1500
        # Choose inner_length = 40, inner_width = 20 (area = 800, roughly 1/4 of 6000 is 1500)
        # Let's use 40 x 20 = 800... let's try 50 x 30 = 1500 which is exactly 1/4
        inner_length = 50.0   # X direction
        inner_width = 30.0    # Y direction
    
        # Small gap from the bottom edge
        gap = 5.0  # 5mm gap from bottom edge
    
        # The plate spans from -plate_width/2 to +plate_width/2 in Y
        # Bottom edge is at Y = -plate_width/2 = -30
        # Inner rectangle center Y position:
        # Bottom of inner rect = center_y - inner_width/2
        # We want: bottom of inner rect = -plate_width/2 + gap
        # So: center_y = -plate_width/2 + gap + inner_width/2
        center_y = -plate_width / 2 + gap + inner_width / 2
        # center_y = -30 + 5 + 15 = -10
    
        # Create the main plate
        result = (
            cq.Workplane("XY")
            .rect(plate_length, plate_width)
            .extrude(plate_height)
        )
    
        # Now cut the inner rectangle through the plate
        # Work on the top face, then cut downward
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(0, center_y)
            .rect(inner_length, inner_width)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00684686/gpt_generated.stl')
