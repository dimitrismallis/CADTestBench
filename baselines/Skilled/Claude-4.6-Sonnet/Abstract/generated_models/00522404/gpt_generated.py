
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_size = 20.0        # Square base side length (X and Z dimensions)
    base_depth = 5.0        # Small extrusion depth along Y axis for the base
    
    pillar_width = base_size        # Same length as the square (X dimension)
    pillar_depth = base_size * 0.5  # Half the width of the square (Z dimension)
    pillar_height = 150.0           # Very large extrusion along Y axis

    # --- Base: Square on the XZ plane, extruded along Y ---
    # Working on the XZ plane (YZ plane normal is Y), use "XZ" plane
    # In CadQuery, "XZ" plane has normal pointing in +Y direction
    base = (
        cq.Workplane("XZ")
        .rect(base_size, base_size)         # Square in X-Z plane
        .extrude(base_depth)                # Extrude along +Y axis
    )

    # --- Pillar: Smaller rectangle centered at same location, extruded along Y ---
    # Start from the top face of the base (max Y face) and extrude the pillar
    pillar = (
        base
        .faces(">Y")                        # Select the top face (max Y)
        .workplane()                        # Set workplane on that face
        .rect(pillar_width, pillar_depth)   # Smaller rectangle: same X length, half Z width
        .extrude(pillar_height)             # Extrude a large amount along Y
    )

    final_result = pillar
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00522404/gpt_generated.stl")