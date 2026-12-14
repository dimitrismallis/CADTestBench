
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Helper function to create a regular polygon points for reference
    # We'll use CadQuery's polygon functionality
    
    # Layer 1: Large hexagon, rotation 0 degrees, extrude 8mm
    hex1_radius = 20.0
    hex1_extrude = 8.0
    hex1_rotation = 0.0

    # Layer 2: Medium hexagon, rotation 30 degrees (offset vertices), extrude 6mm
    hex2_radius = 14.0
    hex2_extrude = 6.0
    hex2_rotation = 30.0  # rotated 30° so vertices don't align with hex1

    # Layer 3: Smaller hexagon, rotation 0 degrees (offset from hex2 by 30°), extrude 4mm
    hex3_radius = 9.0
    hex3_extrude = 4.0
    hex3_rotation = 0.0  # rotated back, so vertices don't align with hex2 (which is at 30°)

    # Layer 4: Triangle, rotation 15 degrees (vertices won't align with hex3 at 0°), extrude 2mm
    tri_radius = 5.5
    tri_extrude = 2.0
    tri_rotation = 15.0  # 15° offset so vertices don't align with hex3

    # Build layer 1 - base hexagon
    layer1 = (
        cq.Workplane("XY")
        .polygon(6, hex1_radius * 2, forConstruction=False)
        .extrude(hex1_extrude)
    )

    # Current Z height after layer 1
    z1 = hex1_extrude

    # Build layer 2 - medium hexagon on top of layer 1
    layer2 = (
        cq.Workplane("XY")
        .workplane(offset=z1)
        .polygon(6, hex2_radius * 2, forConstruction=False)
        .extrude(hex2_extrude)
    )
    # Rotate layer2 by hex2_rotation degrees around Z axis
    layer2 = layer2.rotate((0, 0, 0), (0, 0, 1), hex2_rotation)

    # Current Z height after layer 2
    z2 = z1 + hex2_extrude

    # Build layer 3 - smaller hexagon on top of layer 2
    layer3 = (
        cq.Workplane("XY")
        .workplane(offset=z2)
        .polygon(6, hex3_radius * 2, forConstruction=False)
        .extrude(hex3_extrude)
    )
    # Rotate layer3 by hex3_rotation degrees around Z axis
    layer3 = layer3.rotate((0, 0, 0), (0, 0, 1), hex3_rotation)

    # Current Z height after layer 3
    z3 = z2 + hex3_extrude

    # Build layer 4 - triangle on top of layer 3
    layer4 = (
        cq.Workplane("XY")
        .workplane(offset=z3)
        .polygon(3, tri_radius * 2, forConstruction=False)
        .extrude(tri_extrude)
    )
    # Rotate triangle by tri_rotation degrees around Z axis
    layer4 = layer4.rotate((0, 0, 0), (0, 0, 1), tri_rotation)

    # Combine all layers
    result = layer1.union(layer2).union(layer3).union(layer4)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00853706/gpt_generated.stl")