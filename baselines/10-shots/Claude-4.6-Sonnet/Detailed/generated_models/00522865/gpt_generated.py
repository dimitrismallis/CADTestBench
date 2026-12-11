
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Step 1: Create the rectangular base
    base_length = 1.5
    base_width = 1.2
    base_height = 0.147638

    base = cq.Workplane("XY").box(base_length, base_width, base_height)

    # Step 2: Cut out a rectangular hollow in the center of the base
    hollow_length = 0.975
    hollow_width = 0.675
    hollow_depth = 0.11811

    # The hollow is cut from the top face, centered
    base = (
        base
        .faces(">Z").workplane()
        .rect(hollow_length, hollow_width)
        .cutBlind(hollow_depth)
    )

    # Step 3: Add a second rectangle on top of the base, centered
    second_length = 1.25274
    second_width = 0.982742
    second_height = 0.041339

    second_rect = (
        cq.Workplane("XY")
        .workplane(offset=base_height / 2 + second_height / 2)
        .box(second_length, second_width, second_height)
    )

    assembly = base.union(second_rect)

    # Step 4: Add the third rectangle on top of the second rectangle
    # Positioned 0.390573 units from the end and 0.314204 units from the side
    third_length = 0.059055
    third_width = 0.11811
    third_height = 0.088583

    # The second rectangle top face is at z = base_height/2 + second_height
    second_top_z = base_height / 2 + second_height

    # Position from end: 0.390573 from the end of second rectangle
    # The second rectangle extends from -second_length/2 to +second_length/2
    # "from the end" means from one end along the length axis
    # Center of third rect along X: -second_length/2 + 0.390573 + third_length/2
    # But let's interpret: distance from end = 0.390573, so center at:
    # x_pos = second_length/2 - 0.390573 - third_length/2 (from the positive end)
    # Actually, let's place it at distance 0.390573 from one end:
    x_pos = -second_length / 2 + 0.390573 + third_length / 2

    # "from the side" means from one side along the width axis
    # y_pos = second_width/2 - 0.314204 - third_width/2
    y_pos = second_width / 2 - 0.314204 - third_width / 2

    third_z = second_top_z + third_height / 2

    third_rect = (
        cq.Workplane("XY")
        .workplane(offset=third_z)
        .center(x_pos, y_pos)
        .box(third_length, third_width, third_height)
    )

    assembly = assembly.union(third_rect)

    # Step 5: Mirror the third rectangle on the opposite side
    # Mirror along X axis (opposite end of second rectangle)
    x_pos_mirror = second_length / 2 - 0.390573 - third_length / 2

    third_rect_mirror = (
        cq.Workplane("XY")
        .workplane(offset=third_z)
        .center(x_pos_mirror, y_pos)
        .box(third_length, third_width, third_height)
    )

    assembly = assembly.union(third_rect_mirror)

    # Step 6: Translate the entire assembly so the base is centered vertically at its half height
    # The base is currently centered at z=0, so it spans from -base_height/2 to +base_height/2
    # "centered vertically at its half height" means the base bottom is at z

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00522865/gpt_generated.stl")