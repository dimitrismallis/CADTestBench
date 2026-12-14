
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 0.043025      # This will be the extrusion depth (thickness)
    width  = 0.985934      # Width of the rectangle (X direction)
    height = 1.0           # Height of the rectangle (Y direction) - base for cuts
    extrude_depth = 1.39258  # Extrusion height (Z direction)

    # Cut parameters
    # "remaining top edge lengths are equal to the height of the box minus 1.19693"
    # This means the top edge (after cuts) has length = height - 1.19693
    # But height=1.0 would give negative, so interpret 'height' as the full rectangle height
    # Let's re-read: rectangle dimensions are length=0.043025, width=0.985934
    # The "height of the box" likely refers to the width dimension (0.985934) used as height in 2D sketch
    # Actually, let's treat the 2D sketch as: width_2d = 0.985934, height_2d = some value
    # Re-reading: "rectangle with dimensions 0.043025 units in length, 0.985934 units in width"
    # In 2D sketch: let's say X = 0.985934 (width), Y = height_2d
    # "remaining top edge lengths are equal to the height of the box minus 1.19693"
    # This suggests height_2d > 1.19693, so height_2d must be larger
    # The extrude is 1.39258, so perhaps height_2d = 1.39258? 
    # Then top_edge = 1.39258 - 1.19693 = 0.19565
    # "width of each cut from the side edges = (box_width - 0.563939) / 2"
    # cut_x = (0.985934 - 0.563939) / 2 = 0.421995 / 2 = 0.210998

    # Let's use:
    # 2D sketch rectangle: W = 0.985934 (x-axis), H = 1.39258 (y-axis, same as extrude)
    # top_edge_remaining = H - 1.19693 = 1.39258 - 1.19693 = 0.19565
    # cut_x = (W - 0.563939) / 2 = (0.985934 - 0.563939) / 2 = 0.210998
    # The extrusion depth = 0.043025 (the "length" parameter)

    W = 0.985934
    H = 1.39258
    extrude_h = 0.043025  # extrude by the "length" dimension

    top_edge = H - 1.19693          # = 0.19565
    cut_x = (W - 0.563939) / 2     # = 0.210998

    # The irregular hexagon vertices (starting bottom-left, going clockwise):
    # Bottom-left:  (0, 0)
    # Bottom-right: (W, 0)
    # Right side up to cut start: (W, H - cut_y) -- but cuts are on top corners
    # The cut removes top-left and top-right corners
    # cut_x = horizontal distance from each side edge
    # The top edge goes from (cut_x, H) to (W - cut_x, H)
    # The diagonal cuts connect:
    #   Left cut:  from (0, H - something) to (cut_x, H)
    #   Right cut: from (W, H - something) to (W - cut_x, H)
    # 
    # "remaining top edge lengths are equal to H - 1.19693"
    # top_edge length = (W - cut_x) - cut_x = W - 2*cut_x = 0.563939 ✓
    # 
    # For the cut height (vertical component of diagonal):

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00681547/gpt_generated.stl")