
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    main_length = 0.982759
    main_width = 0.124138
    extrude_height = 0.827586

    # Corner cutout dimensions
    cutout_length = 0.444828
    cutout_width = main_width  # same width as main rectangle

    # The remaining middle section length
    # Total length = 0.982759
    # Two cutouts each 0.444828 from left and right
    # Middle section = 0.982759 - 2 * 0.444828 = 0.093103

    # Build the profile using a closed wire
    # Start from bottom-left corner and go clockwise
    # The shape is a rectangle with bottom-left and bottom-right corners cut out
    # 
    # The profile (viewed from above, in XY plane):
    # Bottom edge has two notches cut from left and right corners
    # 
    # Points (starting from top-left, going clockwise):
    # Top-left:     (0, main_width)
    # Top-right:    (main_length, main_width)
    # Bottom-right corner cut starts at (main_length, main_width) going down
    # The cutout removes bottom-right: from x=(main_length - cutout_length) to x=main_length, y=0 to y=main_width
    # The cutout removes bottom-left:  from x=0 to x=cutout_length, y=0 to y=main_width
    #
    # So the shape looks like a "bridge" or "H" rotated:
    # It's the main rectangle MINUS the two bottom corner rectangles
    # 
    # Since cutout_width == main_width, cutting full width means the corners are fully removed
    # leaving only the middle strip at the bottom connected to the top
    #
    # Wait - if cutout_width == main_width (full height of rectangle), 
    # then cutting both corners leaves only the middle section as a thin strip.
    # The shape would be: a rectangle with two rectangular notches cut from bottom corners,
    # each notch going the full height. This leaves a T or I shape... 
    # Actually it leaves just the middle vertical strip since cutouts span full width.
    #
    # Let me re-read: "cut out from bottom left and bottom right corners"
    # with "same width as main rectangle" - this means the cutout width = 0.124138
    # which equals the main rectangle width. So the cutouts go all the way through vertically.
    # The remaining shape is just the middle portion: a rectangle of 
    # (main_length - 2*cutout_length) x main_width = 0.093103 x 0.124138
    #
    # But that seems too simple. Let me reconsider: perhaps "width" here refers to 
    # the shorter dimension of the cutout matching the shorter dimension of the main rect,
    # meaning the cutout has length=0.444828 (along X) and width=0.124138 (along Y).
    # If the main rect is in XY plane with length along X and width along Y,
    # then cutting full-width (Y) rectangles from corners leaves a middle strip.
    #
    # More likely interpretation: the cutouts have the same WIDTH (Y-dimension = 0.124138)
    # but this creates a shape that's just the middle. Let me build it as a proper profile
    # where the cutouts don't go full height - perhaps "width" means the cutout's 
    # own width which equals the main rectangle's width dimension but applied differently.
    #
    # I'll interpret it as: main rect is length x width (0.982759 x 0.124138),
    # cutouts are taken from bottom corners with cutout_length along the long axis
    # and cutout_width = main_width along the short axis (full height cut).
    # This gives a middle bridge piece.
    # 
    # Building the profile as a closed polygon:

    ml = main_length
    mw = main_width
    cl = cutout_length

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00984234/gpt_generated.stl")