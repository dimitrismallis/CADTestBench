
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_width = 0.399631
    rect_height = 0.091591
    extrude_depth = 0.133054
    semi_hex_max_width = 0.188808
    semi_hex_length = rect_width * (2.0 / 3.0)  # 2/3 of rectangle's length

    # We'll build the combined profile as a closed 2D polygon
    # The rectangle sits in XY plane, width along X, height along Y
    # The semi-hexagonal section attaches to the longer edge (bottom edge, y=0)
    # and extends downward (negative Y direction)
    
    # Rectangle corners (bottom-left to top-left going CCW):
    # (0, 0), (rect_width, 0), (rect_width, rect_height), (0, rect_height)
    
    # Semi-hexagonal section:
    # Attaches to the bottom edge of the rectangle (y=0)
    # Starts at x=0, extends to x=semi_hex_length
    # Maximum width (in -Y direction) = semi_hex_max_width
    # A semi-hexagon has 4 points on the outer edge (like half a hexagon)
    # The semi-hex has 3 segments on the outer side:
    # Point 1: (0, 0) - start at rectangle corner
    # Point 2: (semi_hex_length * 1/3, -semi_hex_max_width/2) - first angled point
    # Point 3: (semi_hex_length * 2/3, -semi_hex_max_width) - middle (max width)  
    # Wait, let me reconsider - semi-hexagon means half a regular hexagon
    # A regular hexagon has 6 vertices. Half of it (3 outer vertices + 2 end points on the flat edge)
    # The flat edge goes from (0,0) to (semi_hex_length, 0)
    # The 3 outer vertices form the curved part
    
    # For a semi-hexagon: divide the base into 3 equal parts
    # The outer vertices are at:
    # x = semi_hex_length/3, y = -semi_hex_max_width/2  (angled)
    # x = semi_hex_length/2, y = -semi_hex_max_width    (tip - but this is semi-hex with 3 outer points)
    # Actually for a proper semi-hexagon (half regular hexagon):
    # Base length = semi_hex_length
    # The 4 outer points (3 segments):
    # p1 = (0, 0)
    # p2 = (semi_hex_length/3, -semi_hex_max_width)  -- but need to check geometry
    # 
    # Let me use a standard semi-hexagon: 
    # Base from (0,0) to (L,0), with 3 outer vertices
    # For regular hexagon half: vertices at 1/6, 1/2, 5/6 of base... 
    # Actually simplest: 4 outer points creating 3 equal segments
    
    L = semi_hex_length
    W = semi_hex_max_width
    
    # Semi-hexagon outer points (below the rectangle base edge):
    # Start: (0, 0)
    # p1: (L/3, -W/2)  -- angled down
    # p2: (L/2, -W)    -- maximum depth at center? No...
    # 
    # Standard semi-hexagon (half of regular hexagon):
    # p1 = (0, 0)
    # p2 = (L/4, -W)  -- not quite
    # 
    # Let me just use: divide base in 3, outer vertices drop to max width at middle segment
    # p1=(0,0), p2=(L/3, -W), p3=(2*L/3, -W), p4=(L, 0)
    #

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00996368/gpt_generated.stl")