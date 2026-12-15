
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Bench dimensions
    seat_length = 120      # total length of the bench (Z direction after extrude)
    seat_width = 30        # width of the seat top (X direction)
    seat_thickness = 5     # thickness of the seat board

    leg_width = 8          # width of each leg
    leg_height = 40        # total height of the legs
    crossbar_height = 12   # height of the crossbar from the bottom
    crossbar_thickness = 5 # thickness of the crossbar

    # The 'h' shape is drawn in the XY plane, then extruded along Z.
    # 'h' letter profile:
    #   - Left vertical leg: full height
    #   - Right vertical leg: lower portion only (like the letter 'h')
    #   - Horizontal crossbar connecting them at mid-height
    #   - Seat on top spanning the full width

    # Coordinates for the 'h' profile (closed polygon in XY plane)
    # We'll build it as a series of points forming the outline of 'h'

    # Key x positions
    x0 = 0                          # left edge of left leg
    x1 = leg_width                  # right edge of left leg
    x2 = seat_width - leg_width     # left edge of right leg
    x3 = seat_width                 # right edge of right leg

    # Key y positions
    y0 = 0                          # bottom of legs
    y1 = crossbar_height            # bottom of crossbar
    y2 = crossbar_height + crossbar_thickness  # top of crossbar
    y3 = leg_height                 # top of legs / bottom of seat
    y4 = leg_height + seat_thickness  # top of seat

    # Build the 'h' profile as a closed wire using lineTo
    # Starting from bottom-left of left leg, going clockwise
    h_profile = (
        cq.Workplane("XY")
        .moveTo(x0, y0)
        .lineTo(x1, y0)          # bottom of left leg - right edge
        .lineTo(x1, y1)          # up to crossbar bottom on left side
        .lineTo(x2, y1)          # across to right leg (crossbar bottom)
        .lineTo(x2, y0)          # down to bottom of right leg
        .lineTo(x3, y0)          # right edge of right leg bottom
        .lineTo(x3, y3)          # up right leg to seat level
        .lineTo(x1, y3)          # across top of right leg to left leg top (inner)
        .lineTo(x1, y2)          # down to top of crossbar on left side
        .lineTo(x2, y2)          # across crossbar top (inner gap)
        .lineTo(x2, y3)          # up to seat level on right inner
        .lineTo(x0, y3)          # across to left edge at seat level
        .close()                 # back to start (x0, y0)
    )

    # Extrude the 'h' profile along Z to form the bench body
    bench = h_profile.extrude(seat_length)

    # Add the seat top as a box spanning the full width and length
    seat = (
        cq.Workplane("XY")
        .moveTo(x0, y3)
        .rect(seat_width, seat_thickness, centered=False)
        .extrude(seat_length)
    )

    # Combine bench legs/crossbar with seat
    # The seat rect needs proper positioning
    seat2 = (
        cq.Workplane("XY")
        .box(seat_width, seat_thickness, seat_length,
             centered=False)
        .translate((x0, y3, 0))
    )

    final_result = bench.union(seat2)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00037135/gpt_generated.stl")