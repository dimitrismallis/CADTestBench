
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    sq_side = 1.3125       # inches
    sq_height = 0.0625     # inches
    hole_dia = 0.05        # inches
    hole_radius = hole_dia / 2
    
    cyl_outer_dia = 1.0        # inches
    cyl_inner_dia = 0.9375     # inches
    cyl_outer_r = cyl_outer_dia / 2
    cyl_inner_r = cyl_inner_dia / 2
    cyl_height = 0.6875    # inches
    
    z_offset = 0.03125     # inches
    
    # Corner hole offset from center
    margin = 0.15  # distance from edge to hole center
    corner_offset = sq_side / 2 - margin  # ~0.50625
    
    # Create the square plate
    plate = (
        cq.Workplane("XY")
        .box(sq_side, sq_side, sq_height)
    )
    
    # Add four corner holes through the plate
    plate = (
        plate
        .faces(">Z").workplane()
        .pushPoints([
            ( corner_offset,  corner_offset),
            (-corner_offset,  corner_offset),
            ( corner_offset, -corner_offset),
            (-corner_offset, -corner_offset),
        ])
        .hole(hole_dia)
    )
    
    # Create the hollow cylinder
    # Center it at origin, extrude from bottom of plate through top
    # The cylinder intersects the square in the middle and extends through it
    # Position cylinder so it spans from below the plate to above
    cyl_z_start = -cyl_height / 2  # centered vertically around z=0
    
    hollow_cyl = (
        cq.Workplane("XY")
        .workplane(offset=cyl_z_start)
        .circle(cyl_outer_r)
        .circle(cyl_inner_r)
        .extrude(cyl_height)
    )
    
    # Union plate and hollow cylinder
    assembly = plate.union(hollow_cyl)
    
    # Translate the entire assembly slightly in Z
    assembly = assembly.translate((0, 0, z_offset))
    
    return assembly

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00983173/gpt_generated.stl")