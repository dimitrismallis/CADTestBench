
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Pipe dimensions
    outer_diameter = 1.0  # Assumed outer diameter
    
    # First half: smaller hole
    small_hole_radius = 0.332143 / 2
    first_height = 0.242143
    
    # Second half: larger hole
    large_hole_radius = 0.728571 / 2
    second_height = 0.321568
    
    outer_radius = outer_diameter / 2
    
    # Create first section of pipe (smaller hole)
    first_section = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(small_hole_radius)
        .extrude(first_height)
    )
    
    # Create second section of pipe (larger hole) starting at the top of the first section
    second_section = (
        cq.Workplane("XY")
        .workplane(offset=first_height)
        .circle(outer_radius)
        .circle(large_hole_radius)
        .extrude(second_height)
    )
    
    # Combine both sections
    result = first_section.union(second_section)
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00039681/gpt_generated.stl")