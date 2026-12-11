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
        sq = 20.0        # square side length
        rw = 3.0         # rectangle width (protrusion amount)
        rh = 6.0         # rectangle height = 2 * rw
        depth = 3.0      # extrusion depth
    
        # Half dimensions for convenience
        hs = sq / 2      # half square = 10
        rh2 = rh / 2    # half rectangle height = 3
    
        # Sketch the closed profile in XY plane
        # Starting from top-left corner of square, going clockwise:
        # The profile includes the square body plus left and right rectangular protrusions
    
        result = (
            cq.Workplane("XY")
            .moveTo(-hs, hs)                    # top-left corner of square
            .lineTo(hs, hs)                     # top edge → top-right corner
            .lineTo(hs, rh2)                    # right side down to top of right rect
            .lineTo(hs + rw, rh2)              # right rect top-right
            .lineTo(hs + rw, -rh2)             # right rect bottom-right
            .lineTo(hs, -rh2)                  # right rect bottom-left (back to square)
            .lineTo(hs, -hs)                   # right side down to bottom-right corner
            .lineTo(-hs, -hs)                  # bottom edge → bottom-left corner
            .lineTo(-hs, -rh2)                 # left side up to bottom of left rect
            .lineTo(-hs - rw, -rh2)           # left rect bottom-left
            .lineTo(-hs - rw, rh2)            # left rect top-left
            .lineTo(-hs, rh2)                  # left rect top-right (back to square)
            .lineTo(-hs, hs)                   # left side up to top-left corner
            .close()
            .extrude(depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997065/gpt_generated.stl')
