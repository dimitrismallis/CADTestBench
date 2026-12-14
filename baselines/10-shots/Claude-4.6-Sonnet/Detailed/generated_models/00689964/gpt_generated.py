
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create the hexagonal head
    hex_head = (
        cq.Workplane("XY")
        .polygon(6, 2 * 0.61859)  # polygon takes number of sides and diameter (2 * side length for regular hex)
        .extrude(0.214286)
    )
    
    # Create the cylindrical bolt/shaft on top of the hex head
    bolt = (
        cq.Workplane("XY")
        .workplane(offset=0.214286)
        .circle(0.321427 / 2)
        .extrude(0.75025)
    )
    
    # Combine the hex head and bolt
    result = hex_head.union(bolt)
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00689964/gpt_generated.stl")