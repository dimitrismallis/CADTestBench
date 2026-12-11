
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Pentagon dimensions
    rect_height = 0.2727275
    rect_length = 0.477273
    tri_base = 0.204545
    extrude_width = 0.75

    # The rectangular base is centered at origin
    # Rectangle: from -rect_length/2 to rect_length/2 in X, from 0 to rect_height in Y
    half_rect = rect_length / 2
    half_tri = tri_base / 2

    # Triangle sits on top of the rectangle
    # Triangle base goes from -tri_base/2 to tri_base/2 at y = rect_height
    # Triangle apex is at x=0, y = rect_height + triangle_height
    # The triangle base is centered on the rectangle
    # We need to determine triangle height - since only base is given,
    # we'll make it an isosceles triangle where the sides connect the
    # rectangle top corners to the triangle apex
    # The triangle base (0.204545) is smaller than the rectangle (0.477273)
    # so the triangle base is centered on top of the rectangle

    # For the triangle height, we'll use the remaining portion
    # Let's assume the triangle apex connects the outer top corners of the rectangle
    # to form a proper pentagon shape
    # Pentagon: bottom-left, bottom-right, top-right, apex, top-left
    # where top-right and top-left are at the rectangle top corners
    # and the triangle base is defined by the apex position

    # Actually, let's interpret: the triangle base = 0.204545 is the base of the triangle
    # The triangle sits centered on top of the rectangle
    # For a regular-ish pentagon feel, let's compute triangle height using
    # the rectangle top corners as the triangle base endpoints offset inward

    # Pentagon vertices (going counterclockwise from bottom-left):
    # 1. Bottom-left:  (-rect_length/2, 0)
    # 2. Bottom-right: ( rect_length/2, 0)
    # 3. Top-right:    ( rect_length/2, rect_height)
    # 4. Apex:         (0, rect_height + tri_height)
    # 5. Top-left:     (-rect_length/2, rect_height)

    # The triangle base spans from top-left to top-right = rect_length
    # But the problem says triangle base = 0.204545
    # So the triangle base is the top edge of the triangle (at the apex level? No...)
    # Let's interpret tri_base as the width at the top of the triangle (apex is a point, so base = rect_length)
    # 
    # Re-interpreting: the pentagon has 5 vertices:
    # Bottom rectangle: 4 corners, but shares top edge with triangle
    # Triangle base = top of rectangle = rect_length? No, tri_base != rect_length
    #
    # Most natural interpretation: 
    # The pentagon bottom is a rectangle (rect_length x rect_height)
    # The top is a triangle with base = rect_length and the apex offset
    # tri_base = 0.204545 might be the horizontal extent of the triangle sides
    # 
    # Let's go with: triangle has base = rect_length, and the apex is centered
    # with triangle height derived from some proportion, and tri_base is apex width (point = 0)
    # 
    # Simplest: make a house-shaped pentagon
    # Rectangle base: rect_length wide, rect_height tall
    # Triangle on top: same base as rectangle, with apex at center top
    # tri_base given as the triangle's own base = rect_length (they differ, so use as given)
    # 
    # Final interpretation: 5 vertices forming a house shape:
    # The rectangle is rect_length wide, the triangle base is tri_base wide (centered)
    # This gives a non-standard pentagon with 5 distinct vertices

    # Triangle height - let's use a reasonable proportion
    tri_height = tri_base * math.sqrt(3) / 2  # equilateral-like

    

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670105/gpt_generated.stl")