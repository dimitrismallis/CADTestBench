
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    plate_length = 0.75          # length along X
    plate_width  = 0.605769      # width along Y
    extrude_h    = 0.018035      # extrusion height

    # Trapezium parameters
    trap_base    = 0.375         # length of the longer (bottom) base
    leg_length   = 0.028846      # length of the angled sides
    base_angle   = 45.0          # degrees

    # The top (shorter) side of the trapezium
    # With 45° base angle: horizontal projection of each leg = leg_length * cos(45°)
    leg_horiz = leg_length * math.cos(math.radians(base_angle))
    leg_vert  = leg_length * math.sin(math.radians(base_angle))
    trap_top  = trap_base - 2.0 * leg_horiz   # top width

    # --- Position of trapezium ---
    # The trapezium base is attached to the shorter edge of the rectangle.
    # The shorter edge is at x = -plate_length/2 (left edge), running along Y.
    # "Slightly to the right of center of the shorter edge" means the trapezium
    # center is offset slightly in +Y from the midpoint of that edge.
    # We interpret "right of center" as a small positive Y offset.
    trap_center_y = 0.02  # slight offset to the right of center

    # The trapezium base sits along x = -plate_length/2, centered at trap_center_y.
    # The trapezium extends in the -X direction (outward from the plate).
    trap_base_x = -plate_length / 2.0
    trap_top_x  = trap_base_x - leg_vert   # top edge is inset (further left)

    # Base corners of trapezium (at x = trap_base_x)
    b_left  = (trap_base_x, trap_center_y - trap_base / 2.0)
    b_right = (trap_base_x, trap_center_y + trap_base / 2.0)

    # Top corners of trapezium (at x = trap_top_x)
    t_left  = (trap_top_x, trap_center_y - trap_top / 2.0)
    t_right = (trap_top_x, trap_center_y + trap_top / 2.0)

    # --- Build the combined profile ---
    # We draw the full outline: rectangle + trapezium as one closed wire.
    # Rectangle corners (plate centered at origin):
    # Bottom-left: (-plate_length/2, -plate_width/2)
    # Bottom-right: ( plate_length/2, -plate_width/2)
    # Top-right:    ( plate_length/2,  plate_width/2)
    # Top-left:     (-plate_length/2,  plate_width/2)
    #
    # The trapezium is attached to the left edge (x = -plate_length/2).
    # We split the left edge into three segments:
    #   bottom-left corner → b_left (bottom of trap base)
    #   b_left → t_left (left leg of trap)
    #   t_left → t_right (top of trap)
    #   t_right → b_right (right leg of trap)
    #   b_right → top-left corner of rectangle

    rect_bl = (-plate_length / 2.0, -plate_width / 2.0)
    rect_br = ( plate_length / 2.0, -plate_width / 2.0)
    rect_tr = ( plate_length / 2.0,  plate_width / 2.0)
    rect_tl = (-plate_length / 2.0,  plate_width / 2.0)

    # Build closed wire by listing all vertices in order
    pts = [
        rect_bl,   # start at

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670960/gpt_generated.stl")