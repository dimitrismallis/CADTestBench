
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Overall dimensions
    table_width   = 60.0   # total width of the table (X direction)
    table_depth   = 40.0   # depth of the extrusion (Y direction)
    leg_height    = 30.0   # height of the vertical legs
    horiz_thick   = 10.0   # thickness of the horizontal surface

    # The horizontal section has width W, legs have width 2*W
    # Total width = left_leg + horizontal_gap + right_leg
    # We choose leg_width = 2 * horiz_unit, and the horizontal section
    # spans the full table_width between the outer edges of the legs.
    # Let's define:
    #   leg_width  = 2 * unit
    #   inner_span = table_width - 2 * leg_width  (the gap between legs)
    # The "horizontal section" width (the bar connecting the two legs)
    # is the inner_span, and leg_width = 2 * horiz_unit means:
    #   leg_width = 2 * (inner_span / inner_span) ... 
    # Simpler: let unit = table_width / 6  so leg_width = 2*unit, inner = 2*unit
    # That gives table_width = 2*(2*unit) + 2*unit = 6*unit  ✓

    unit       = table_width / 6.0   # base unit
    leg_width  = 2.0 * unit          # width of each leg column
    inner_span = table_width - 2.0 * leg_width  # gap between inner faces of legs

    # Hole parameters
    hole_radius = 5.0

    # Total height of the U-shape profile
    total_height = leg_height + horiz_thick

    # --- Build the U-shaped 2D profile on the XZ plane ---
    # The profile is drawn in 2D (X horizontal, Z vertical).
    # Origin is at the bottom-center of the U.
    #
    # The U shape (upside-down table cross-section):
    #   - Two legs going UP from the horizontal bar
    #   - Horizontal bar at the BOTTOM connecting the legs
    #
    # Vertices of the U profile (going counter-clockwise):
    #   Bottom-left outer  : (-table_width/2,  0)
    #   Bottom-right outer : ( table_width/2,  0)
    #   Top-right outer    : ( table_width/2,  total_height)
    #   Top-right inner    : ( table_width/2 - leg_width,  total_height)
    #   Step-right         : ( table_width/2 - leg_width,  horiz_thick)
    #   Step-left          : (-table_width/2 + leg_width,  horiz_thick)
    #   Top-left inner     : (-table_width/2 + leg_width,  total_height)
    #   Top-left outer     : (-table_width/2,  total_height)
    #
    # This gives an upside-down U (∩ shape) which, when the object is
    # oriented with legs pointing up, resembles an inverted table.

    hw = table_width / 2.0
    lw = leg_width

    # Build the closed wire for the U profile using the XZ plane
    profile = (
        cq.Workplane("XZ")
        .moveTo(-hw, 0)
        .lineTo( hw, 0)
        .lineTo( hw, total_height)
        .lineTo( hw - lw, total_height)
        .lineTo( hw - lw, horiz_thick)
        .lineTo(-hw + lw, horiz_thick)
        .lineTo(-hw + lw, total_height)
        .lineTo(-hw, total_height)
        .close()
    )

    # Extrude the profile along Y axis (depth direction)
    table_solid =

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00996001/gpt_generated.stl")