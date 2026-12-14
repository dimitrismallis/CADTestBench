
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    extrude_depth = 40  # depth of extrusion (thickness of the mountain range)

    # Center equilateral triangle parameters
    center_base = 60.0  # base width of the center equilateral triangle
    center_height = center_base * math.sqrt(3) / 2  # height of equilateral triangle

    # The base of all triangles sits on y=0
    # Center triangle is centered at x=0
    # So center triangle vertices:
    #   Left base:  (-center_base/2, 0)
    #   Right base: ( center_base/2, 0)
    #   Apex:       (0, center_height)

    cx_left  = -center_base / 2   # -30
    cx_right =  center_base / 2   #  30
    cx_apex  = 0.0
    cy_apex  = center_height       # ~51.96

    # Left acute-angled scalene triangle
    # Shares the left edge of the center triangle
    # Base goes further left, apex is at a different height
    left_outer_x  = cx_left - 50.0   # -80
    left_apex_x   = cx_left - 20.0   # -50  (shifted inward for scalene shape)
    left_apex_y   = center_height * 0.65  # shorter than center peak

    # Left triangle vertices:
    #   Right base: (cx_left, 0)       = (-30, 0)
    #   Left base:  (left_outer_x, 0)  = (-80, 0)
    #   Apex:       (left_apex_x, left_apex_y)

    # Right acute-angled scalene triangle
    # Shares the right edge of the center triangle
    right_outer_x = cx_right + 50.0  # 80
    right_apex_x  = cx_right + 20.0  # 50  (shifted inward for scalene shape)
    right_apex_y  = center_height * 0.75  # different height from left for variety

    # Right triangle vertices:
    #   Left base:  (cx_right, 0)       = (30, 0)
    #   Right base: (right_outer_x, 0)  = (80, 0)
    #   Apex:       (right_apex_x, right_apex_y)

    # --- Build the combined mountain profile as a single closed polygon ---
    # Traverse the outline counter-clockwise (or clockwise — CadQuery handles both):
    # Start at far left base, go right along the base, then trace the peaks back.
    #
    # Base (left to right):
    #   (left_outer_x, 0) -> (cx_left, 0) -> (cx_right, 0) -> (right_outer_x, 0)
    #
    # Right side up and over:
    #   (right_outer_x, 0) -> (right_apex_x, right_apex_y) -> (cx_right, 0)  [already visited]
    #
    # We need to trace the full outline without revisiting shared base points.
    # The outline of the combined shape (all three triangles sharing a common base):
    #
    #   Far left base -> left apex -> shared point (cx_left,0) is INTERIOR on base
    #   Actually the shared base points are interior to the overall base line.
    #   The outer silhouette is:
    #     Bottom: left_outer_x -> right_outer_x  (straight line along y=0)
    #     Right slope: right_outer_x -> right_apex -> cx_right (inner valley) -> cx_apex (center peak) -> cx_left (inner valley) -> left_apex -> left_outer_x
    #
    # So the profile polygon vertices (going around the outline):

    profile_pts = [
        (left_outer_x,  0),               # 1. far left base
        (right_outer_x

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00671898/gpt_generated.stl")