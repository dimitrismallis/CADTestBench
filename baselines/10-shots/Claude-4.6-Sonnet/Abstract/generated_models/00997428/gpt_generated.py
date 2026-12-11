
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Bucket dimensions
    outer_radius = 30       # mm
    inner_radius = 27       # mm (wall thickness = 3mm)
    bucket_height = 50      # mm
    hole_depth = 47         # mm (doesn't go all the way through)

    # Create the outer cylinder (bucket body)
    bucket = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(bucket_height)
    )

    # Create the inner hollow (negative extrusion from the top)
    # We extrude from the top face downward by hole_depth
    inner_hole = (
        cq.Workplane("XY")
        .workplane(offset=bucket_height)
        .circle(inner_radius)
        .extrude(hole_depth, combine=False)
    )

    # Subtract the inner cylinder from the bucket to create the hollow
    bucket = bucket.cut(inner_hole)

    # Handle (rod) dimensions
    rod_radius = 2.5        # mm
    # Rod length slightly larger than the diameter of the cylinder
    rod_length = outer_radius * 2 + 10  # diameter + 10mm extra

    # Place the rod near the top of the bucket
    # The rod runs along the X-axis, passing through both sides of the cylinder
    # Position it at height = bucket_height - 5mm (near the top)
    rod_height = bucket_height - 5

    # Create the horizontal rod along the X-axis
    rod = (
        cq.Workplane("YZ")
        .workplane(offset=-rod_length / 2)
        .circle(rod_radius)
        .extrude(rod_length)
        .translate((0, 0, rod_height))
    )

    # Combine the bucket and the rod
    result = bucket.union(rod)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997428/gpt_generated.stl")