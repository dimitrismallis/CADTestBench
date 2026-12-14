
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Lego brick dimensions
    stud_width = 8.0        # standard Lego stud spacing (mm)
    brick_height = 9.6      # standard Lego brick height (almost 2x the width... we'll use ~15.2 for elongated)
    
    # Let's define: square side = 8mm, extrusion = ~15.2mm (almost 2x)
    side = 8.0
    height = side * 1.9     # almost twice the side length
    wall_thickness = 1.2
    stud_height = height / 7.0   # about 1/7th the height
    stud_radius = 2.4       # standard stud radius

    # 1) Extrude the base square
    brick = (
        cq.Workplane("XY")
        .rect(side, side)
        .extrude(height)
    )

    # 2) Hollow out the brick from the bottom, keeping the top wall
    # Shell: remove the bottom face to create an open-bottom hollow brick
    brick = (
        brick
        .faces("<Z")
        .shell(-wall_thickness)
    )

    # 3) Add a stud on top: extrude a circle on the top face
    brick = (
        brick
        .faces(">Z")
        .workplane()
        .circle(stud_radius)
        .extrude(stud_height)
    )

    return brick

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520726/gpt_generated.stl")