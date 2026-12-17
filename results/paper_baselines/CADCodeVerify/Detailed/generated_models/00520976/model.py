import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main body: 0.75 x 0.75 x 0.25
    main = (
        cq.Workplane("XY")
        .rect(0.75, 0.75)
        .extrude(0.25)
    )
    # Small square cutout: 0.15 x 0.15, aligned so its outer corner matches the main body's outer corner
    small_square_size = 0.15
    # The center of the small square should be at (0.75/2 - 0.15/2, 0.75/2 - 0.15/2) = (0.3, 0.3)
    offset = 0.75/2 - small_square_size/2  # 0.375 - 0.075 = 0.3

    result = (
        main
        .faces(">Z").workplane(origin=(0,0,0.25))
        .center(offset, offset)
        .rect(small_square_size, small_square_size)
        .cutBlind(-0.5)  # Cut deeper than the main body to create a through-hole effect
    )
    return result

final_result = create_cad()
