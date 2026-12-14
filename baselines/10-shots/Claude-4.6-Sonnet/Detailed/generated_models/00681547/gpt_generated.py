
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 0.043025   # this is the depth/extrusion? Let's re-read...
    # "rectangle with dimensions 0.043025 units in length, 0.985934 units in width"
    # "extrude this hexagonal sketch by 1.39258 units"
    # So the rectangle is length x width in the XY plane, extruded by 1.39258
    
    rect_length = 0.043025   # along X (height of rectangle in sketch)
    rect_width = 0.985934    # along Y (width of rectangle in sketch)
    extrude_depth = 1.39258
    
    # Cut parameters:
    # "remaining top edge lengths are equal to the height of the box minus 1.19693 units"
    # height of box = rect_length = 0.043025
    # top_edge = rect_length - 1.19693 ... this would be negative, so let's reconsider
    # 
    # Perhaps "height" refers to rect_width (the larger dimension = 0.985934)
    # top_edge = rect_width - 1.19693 = 0.985934 - 1.19693 = negative... still negative
    #
    # Let's try: the extrude depth is the "height of the box"
    # top_edge = extrude_depth - 1.19693 = 1.39258 - 1.19693 = 0.19565
    # That's positive and reasonable!
    
    top_edge = extrude_depth - 1.19693  # = 0.19565
    
    # "width of each cut from the side edges = half of (box_width - 0.563939)"
    # box_width = rect_width = 0.985934
    cut_width = (rect_width - 0.563939) / 2.0  # = (0.985934 - 0.563939) / 2 = 0.210998
    
    # Now build the hexagonal profile in XY plane
    # Rectangle: rect_length (X) x rect_width (Y)
    # We'll place it centered at origin
    
    half_l = rect_length / 2.0   # half of 0.043025 = 0.0215125
    half_w = rect_width / 2.0    # half of 0.985934 = 0.492967
    
    # The "top" corners are cut off. Let's say "top" = +X direction
    # The cut removes a triangle from each top corner
    # cut_width is along Y (from each side edge inward)
    # The cut goes from the top edge down by some amount
    # 
    # After cutting, the top edge has length = rect_width - 2*cut_width = 0.563939
    # The diagonal cut connects:
    #   (half_l, half_w - cut_width) to (half_l - ?, half_w)
    # 
    # The "remaining top edge" = top_edge = 0.19565 is the length along X of the cut face
    # So the cut depth along X = top_edge = 0.19565... but half_l = 0.0215125 < 0.19565
    # 
    # Let me reconsider the orientation:
    # rect_length = 0.043025 (small dimension) -> this is along Y
    # rect_width = 0.985934 (large dimension) -> this is along X
    # 
    # top_edge along Y = rect_length - 1.19693 still negative...
    # 
    # Perhaps the sketch is in XZ plane and extruded along Y?
    # Or perhaps length and width are swapped in my interpretation.
    # 
    # Let me try: rect_width=0.985934 along X, rect_length=0.043025 along Y
    # "top" = +Y direction, half_y = 0.043025/2 = 

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00681547/gpt_generated.stl")