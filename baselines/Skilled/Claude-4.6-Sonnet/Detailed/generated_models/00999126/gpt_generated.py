
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 1.48234
    base_width  = 0.413495
    height      = 0.039009

    # Right cutout parameters
    right_cut_length = 0.147465
    right_cut_width  = 0.183609
    right_cut_offset = 0.115044  # from right edge

    # Left cutout parameters
    left_cut_length  = 0.320737
    left_cut_width   = 0.187173
    left_cut_offset  = 0.101171  # from left edge

    # The base rectangle is centered at origin in XY plane.
    # X range: [-base_length/2, +base_length/2]
    # Y range: [-base_width/2,  +base_width/2]

    half_l = base_length / 2.0
    half_w = base_width  / 2.0

    # --- Right cutout ---
    # Positioned 'right_cut_offset' from the right edge (right edge at +half_l)
    # The cutout extends inward from the right edge.
    # Center X of right cutout:
    right_cut_cx = half_l - right_cut_offset - right_cut_length / 2.0
    # The cutout is on the right side, so it protrudes from the right edge outward
    # Actually: "positioned X units from the right edge" means the cutout starts
    # at right_cut_offset from the right edge and extends inward by right_cut_length.
    # But since it's a cutout on the edge, it likely cuts into the width (Y direction).
    # Re-reading: cutouts on left and right EDGES (the long edges, i.e., top/bottom in Y).
    # Let's interpret: left/right edges = the short edges (at min/max X).
    # The cutout is a notch cut from the short edge inward.

    # Right cutout: on the right short edge (at +half_l)
    # - positioned 0.115044 from the right edge means the cutout starts 0.115044 from the edge
    #   Wait - "positioned X units from the right edge" likely means the near side of the
    #   cutout is X units from the edge, so the cutout occupies:
    #   X: from (half_l - right_cut_offset - right_cut_length) to (half_l - right_cut_offset)
    #   But that would be an interior cutout, not an edge cutout.
    #
    # More natural interpretation: the cutout is a notch cut INTO the right edge.
    # The cutout width (0.183609) cuts into the body from the right edge.
    # The cutout length (0.147465) is the extent along Y.
    # "positioned 0.115044 from the right edge" = the cutout's near face is 0.115044 from edge?
    # OR the cutout center is 0.115044 from the edge?
    #
    # Let's use: cutout is a rectangular notch on the right edge.
    # - Depth into body (X direction): right_cut_width = 0.183609
    # - Extent along Y: right_cut_length = 0.147465
    # - The cutout is offset 0.115044 along Y from the right edge... 
    #   but "right edge" is a short edge, so offset along Y makes sense.
    # - Center Y of right cutout: -half_w + right_cut_offset + right_cut_length/2

    # Right cutout center:
    right_cut_cx = half_l - right_cut_width / 2.0   # centered on right edge, depth into body
    right_cut_cy = -half_w + right_cut_offset + right_cut_length / 2.0

    # Left cutout center:
    left_cut_cx = -half_l + left_cut_width / 2.0    # centered on left edge, depth into body
    

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00999126/gpt_generated.stl")