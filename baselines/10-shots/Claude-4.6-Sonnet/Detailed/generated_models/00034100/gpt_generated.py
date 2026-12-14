
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Block dimensions
    length = 0.47368
    width = 0.31579
    height = 0.75

    # Cylinder (hole) parameters
    cyl_diameter = 0.196206
    cyl_radius = cyl_diameter / 2

    # The top of the cylinder is 0.146132 units below the top surface
    # So the hole starts at top surface and goes down to some depth
    # The cylinder top is at height - 0.146132 from bottom
    # The hole depth from top surface = height - (height - 0.146132) ... 
    # Actually: top of cylinder is 0.146132 below top surface
    # So cylinder top is at z = height - 0.146132
    # The hole is negatively extruded through the block, so it goes from
    # the cylinder top position downward through the block
    # Hole depth from top = 0.196132 (same as slit depth)
    # Let's interpret: hole goes from top surface down, but top of cylinder
    # is 0.146132 below top - meaning the hole starts 0.146132 below top
    # and extends through the block
    
    # Slit parameters
    slit_width = 0.007895
    slit_depth = 0.196132  # depth from top surface

    # Create the main block centered at origin
    block = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Create the circular hole
    # The hole is centered at midpoint of rectangle (x=0, y=0)
    # Top of cylinder is 0.146132 below top surface
    # So cylinder top is at z = height/2 - 0.146132 (in centered coords)
    # The hole goes through the block from that point downward
    # We'll cut from the top surface down through the block
    # Using a cylinder that starts at top and goes through
    
    # Position the hole: centered in XY, cut from top
    # The hole top is 0.146132 below top surface
    # So we start cutting from z = height/2 - 0.146132 downward through block
    
    hole_top_z = height / 2 - 0.146132  # in centered coordinates
    # Hole extends from hole_top_z down through the block bottom
    hole_height = hole_top_z + height / 2  # from hole_top_z to bottom of block
    
    hole_cyl = (
        cq.Workplane("XY")
        .workplane(offset=hole_top_z)
        .circle(cyl_radius)
        .extrude(hole_height, both=False)
    )
    
    # Actually, let's just cut downward from hole_top_z through the block
    # by creating a cylinder solid and subtracting
    hole_solid = (
        cq.Workplane("XY")
        .transformed(offset=(0, 0, hole_top_z))
        .circle(cyl_radius)
        .extrude(hole_height)
    )
    
    block = block.cut(hole_solid)

    # Create the slit
    # Slit extends from top surface down to depth of 0.196132
    # Width = 0.007895, extends from center of hole to shorter edge
    # Shorter edge is along width direction (width = 0.31579)
    # The slit goes from x=0 (center) to x = length/2 (shorter edge in length direction?)
    # Actually shorter edge of rectangle: the rectangle has length=0.47368, width=0.31579
    # Shorter dimension is width=0.31579, so shorter edges are at y = ±width/2
    # The slit extends from top of circular hole to shorter edge
    # So slit goes from y=0 (center, top of hole) to y = width/2 (shorter edge)
    # Slit is in the Y direction, centered at x=0
    
    #

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00034100/gpt_generated.stl")