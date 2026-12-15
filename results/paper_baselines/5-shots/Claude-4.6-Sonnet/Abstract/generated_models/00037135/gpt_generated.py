
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Bench dimensions
    seat_length = 120      # total length of bench (Z extrusion)
    seat_width = 30        # width of seat top
    seat_thickness = 5     # thickness of seat
    leg_width = 8          # width of each leg
    leg_height = 35        # height of legs below seat
    leg_thickness = 8      # thickness of legs (same as leg_width in X)
    crossbar_height = 10   # height of crossbar from bottom
    crossbar_thickness = 5 # thickness of crossbar

    # Total height of the 'h' shape
    total_height = seat_thickness + leg_height  # 40mm total

    # Build the 'h' shape as a 2D profile on the XY plane
    # The 'h' letter shape:
    #   - Left vertical column (full height): from x=0 to x=leg_thickness, y=0 to y=total_height
    #   - Right leg (lower portion): from x=seat_width-leg_thickness to x=seat_width, y=0 to y=leg_height
    #   - Seat top connecting them: from x=0 to x=seat_width, y=leg_height to y=total_height
    #   - Crossbar connecting the two legs at the bottom area

    # We'll use a polygon/wire approach by defining the outline of the 'h' shape
    # The 'h' profile (viewed from front, X horizontal, Y vertical):
    #
    #   ___________________________
    #  |                           |   <- seat top (full width)
    #  |_____________________      |
    #  |     |               |     |   <- transition
    #  |     |               |     |
    #  |     |               |     |   <- legs
    #  |_____|               |_____|
    #
    # Left leg: x=[0, leg_thickness], y=[0, total_height]
    # Right leg: x=[seat_width-leg_thickness, seat_width], y=[0, leg_height]
    # Seat: x=[0, seat_width], y=[leg_height, total_height]

    lw = leg_thickness  # leg width in X
    sw = seat_width
    st = seat_thickness
    lh = leg_height
    th = total_height

    # Define the 'h' shape outline as a closed polygon
    # Going counter-clockwise from bottom-left:
    points = [
        (0,   0),           # bottom-left of left leg
        (lw,  0),           # bottom-right of left leg
        (lw,  lh),          # top-right of left leg (inner, at seat bottom)
        (sw - lw, lh),      # top-left of right leg (inner, at seat bottom)
        (sw - lw, 0),       # bottom-left of right leg
        (sw,  0),           # bottom-right of right leg
        (sw,  th),          # top-right of seat
        (0,   th),          # top-left of seat
    ]

    # Create the 2D profile using a polyline and extrude along Z
    result = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
        .extrude(seat_length)
    )

    # Center the bench on the origin for better presentation
    # Move so the bench is centered at origin
    result = result.translate((
        -sw / 2,
        -th / 2,
        -seat_length / 2
    ))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00037135/gpt_generated.stl")