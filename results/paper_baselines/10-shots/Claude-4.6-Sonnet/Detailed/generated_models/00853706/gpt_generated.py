
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # First hexagon: side length 1.15342, height 0.249723
    # Default hexagon orientation (flat side up) - 0 degree rotation
    hex1_side = 1.15342
    hex1_height = 0.249723
    
    hex1 = (
        cq.Workplane("XY")
        .polygon(6, hex1_side * 2, circumscribed=True)  # circumscribed=True means side length = radius
        .extrude(hex1_height)
    )
    
    # Second hexagon: side length 0.865066, height 0.199778
    # Rotate by 30 degrees to avoid vertex alignment
    hex2_side = 0.865066
    hex2_height = 0.199778
    rot2 = 30  # degrees
    
    hex2 = (
        cq.Workplane("XY")
        .workplane(offset=hex1_height)
        .transformed(rotate=cq.Vector(0, 0, rot2))
        .polygon(6, hex2_side * 2, circumscribed=True)
        .extrude(hex2_height)
    )
    
    # Third hexagon: side length 0.576711, height 0.099889
    # Rotate by 15 degrees relative to base (different from both above)
    hex3_side = 0.576711
    hex3_height = 0.099889
    rot3 = 15  # degrees
    
    hex3 = (
        cq.Workplane("XY")
        .workplane(offset=hex1_height + hex2_height)
        .transformed(rotate=cq.Vector(0, 0, rot3))
        .polygon(6, hex3_side * 2, circumscribed=True)
        .extrude(hex3_height)
    )
    
    # Triangle: effective radius ~0.228054, height 0.079911
    # Triangle vertices at 120 degree intervals
    # Rotate by 20 degrees to avoid alignment with hexagon vertices
    tri_radius = 0.228054
    tri_height = 0.079911
    rot4 = 20  # degrees - avoids 0, 15, 30 degree alignments
    
    tri_z = hex1_height + hex2_height + hex3_height
    
    tri = (
        cq.Workplane("XY")
        .workplane(offset=tri_z)
        .transformed(rotate=cq.Vector(0, 0, rot4))
        .polygon(3, tri_radius * 2, circumscribed=True)
        .extrude(tri_height)
    )
    
    # Combine all shapes
    result = hex1.union(hex2).union(hex3).union(tri)
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00853706/gpt_generated.stl")