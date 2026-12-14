
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    total_length = 120.0   # total length of the brace
    width = 20.0           # width of the brace
    thickness = 4.0        # extrusion thickness
    radius = width / 2.0  # semi-circle radius = 10mm
    hole_diameter = 6.0    # bolt hole diameter
    
    # The straight portion length between the two semi-circular ends
    straight_length = total_length - width  # 100mm

    # Build the stadium/discorectangle profile using a wire
    # Center the shape at origin on XY plane
    # The shape extends from -straight_length/2 to +straight_length/2 along X
    # with semi-circles of radius=10 on each end

    half_len = straight_length / 2.0  # 50mm

    result = (
        cq.Workplane("XY")
        .sketch()
        .arc((half_len, 0), radius, -90, 180)   # right semi-circle
        .arc((-half_len, 0), radius, 90, 180)   # left semi-circle
        .assemble(tag="face")
        .finalize()
        .extrude(thickness)
    )

    # Hole positions: near the center of each semi-circular end
    hole_offset = half_len  # x offset to center of each semi-circle

    result = (
        result
        .faces(">Z").workplane()
        .pushPoints([(hole_offset, 0), (-hole_offset, 0)])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00032961/gpt_generated.stl")