
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (as provided)
    base_len = 0.307377
    base_wid = 0.307377
    base_extrude_y = 0.012295

    body_len = 0.307377
    body_wid = 0.184426
    body_extrude_y = 0.737705

    # Build on the XZ plane, extruding along +Y
    base = (
        cq.Workplane("XZ")
        .rect(base_len, base_wid)
        .extrude(base_extrude_y)
    )

    # Main pillar body: centered on same location, starts on top of base and extrudes further in +Y
    final_result = (
        base
        .faces(">Y").workplane(centerOption="CenterOfMass")
        .rect(body_len, body_wid)
        .extrude(body_extrude_y)
    )

    return final_result

final_result = create_cad()
