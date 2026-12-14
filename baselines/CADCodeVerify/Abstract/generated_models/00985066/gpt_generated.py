import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    leg_width = 8      # width of each vertical leg (wider than top)
    top_width = 6      # width of the horizontal top (narrower than legs)
    height = 30        # height of the "U"
    total_width = 40   # overall width of the object
    thickness = 6      # thickness (depth) of the table

    leg_height = height - top_width  # vertical columns' height
    leg_x_offset = (total_width / 2) - (leg_width / 2)
    top_y = (height / 2) - (top_width / 2)

    wp = cq.Workplane("XY")

    # Left leg (vertical column, wider than top)
    left_leg = wp.box(leg_width, leg_height, thickness)\
        .translate((-leg_x_offset, -(height/2)+(leg_height/2), 0))

    # Right leg (vertical column, wider than top)
    right_leg = wp.box(leg_width, leg_height, thickness)\
        .translate((leg_x_offset, -(height/2)+(leg_height/2), 0))

    # Top horizontal section (narrower than legs)
    top_section = wp.box(total_width - 2*(leg_width - top_width/2), top_width, thickness)\
        .translate((0, (height/2)-(top_width/2), 0))

    # Combine all parts (no bottom segment)
    u_shape = left_leg.union(right_leg).union(top_section)

    return u_shape

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00985066/gpt_generated.stl')