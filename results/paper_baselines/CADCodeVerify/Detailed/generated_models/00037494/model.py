import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_dim = 0.23077
    padding = 0.023077
    inner_dim = outer_dim - 2 * padding
    length = 0.75

    # Create the outer solid
    pipe = (
        cq.Workplane("XZ")
        .rect(outer_dim, outer_dim)
        .extrude(length)
    )

    # Cut the centered square hole through the entire length
    pipe = (
        pipe.faces(">Y")
        .workplane(centerOption="CenterOfMass")
        .rect(inner_dim, inner_dim)
        .cutBlind(-length)
    )

    return pipe

final_result = create_cad()
