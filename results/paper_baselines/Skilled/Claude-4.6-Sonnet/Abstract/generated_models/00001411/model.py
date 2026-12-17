
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a very long cylinder
    # Radius: 10 mm, Length: 500 mm
    radius = 10
    length = 500

    final_result = cq.Workplane("XY").cylinder(length, radius)

    return final_result

final_result = create_cad()
