import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Rectangle dimensions
        rect_w = 0.985934   # width in X direction
        rect_h = 0.043025   # height in Y direction
        extrude_h = 1.39258  # extrusion depth in Z
    
        # Cut width from each side edge
        cut_w = (rect_w - 0.563939) / 2  # = 0.210998
    
        # Cut height (vertical) - using rect_h as the cut goes full height
        # "top edge lengths equal to height of box minus 1.19693"
        # Interpreting: cut_height = rect_h - (rect_h - 1.19693)... 
        # Just use rect_h as cut height (diagonal cuts go full height)
        cut_h = rect_h  # cuts go from top corners down to bottom
    
        # Hexagon vertices (6 points), centered at origin
        # The rectangle goes from (-rect_w/2, -rect_h/2) to (rect_w/2, rect_h/2)
        # Top two corners are cut: 
        #   Top-left corner cut: removes triangle with base cut_w (horizontal) and height cut_h (vertical)
        #   Top-right corner cut: same
    
        hw = rect_w / 2   # half width = 0.492967
        hh = rect_h / 2   # half height = 0.021513
    
        # 6 vertices (counterclockwise from bottom-left):
        # 1. Bottom-left: (-hw, -hh)
        # 2. Bottom-right: (hw, -hh)
        # 3. Right side top of cut: (hw, hh - cut_h) = (hw, -hh) -- same as bottom if cut_h=rect_h
        # That collapses to 4 points (trapezoid) if cut_h = rect_h
    
        # So let's make cut_h < rect_h to keep vertical sides
        # Use cut_h = rect_h / 2 for a proper hexagon shape
        # OR interpret the formula differently
    
        # "remaining top edge = height of box - 1.19693" where height of box = extrude_h = 1.39258
        # top_edge_length = 1.39258 - 1.19693 = 0.19565
        # But top_edge = rect_w - 2*cut_w = 0.563939, not 0.19565
        # So "top edge lengths" might refer to the DIAGONAL cut edge lengths, not the top flat edge
    
        # Diagonal cut edge length = sqrt(cut_w^2 + cut_h^2) = extrude_h - 1.19693 = 0.19565
        # So: sqrt(cut_w^2 + cut_h^2) = 0.19565
        # cut_h = sqrt(0.19565^2 - cut_w^2) = sqrt(0.038279 - 0.044520) -- negative! doesn't work
        # cut_w = 0.210998 > 0.19565, so this doesn't work either
    
        # Let me just go with a simple interpretation:
        # The hexagon is formed by cutting the top two corners of the rectangle
        # cut_w = 0.210998 (horizontal), cut_h = rect_h (full height = 0.043025)
        # This gives a trapezoid (4 vertices), not hexagon
        # To get hexagon, we need partial height cuts
        # Use cut_h = rect_h / 3 arbitrarily? No...
    
        # SIMPLEST WORKING INTERPRETATION:
        # rect_w = 0.985934, rect_h = 0.043025
        # cut_w = 0.210998
        # cut_h = some fraction of rect_h
        # For a hexagon: need 0 < cut_h < rect_h
        # Use cut_h = rect_h * (1.39258 - 1.19693) / 1.39258 as a ratio? 
        # = rect_h * 0.19565/1.39258 = 0.043025 * 0.14049 = 0.006044
    
        # I'll just use cut_h = rect_h / 2 to get a proper hexagon
        cut_h = rect_h / 2  # = 0.021513
    
        # Vertices (counterclockwise):
        v1 = (-hw, -hh)                    # bottom-left
        v2 = (hw, -hh)                     # bottom-right
        v3 = (hw, hh - cut_h)              # right, before top cut
        v4 = (hw - cut_w, hh)              # top-right (after cut)
        v5 = (-hw + cut_w, hh)             # top-left (after cut)
        v6 = (-hw, hh - cut_h)             # left, before top cut
    
        # Build the hexagonal profile using CadQuery
        result = (
            cq.Workplane("XY")
            .moveTo(v1[0], v1[1])
            .lineTo(v2[0], v2[1])
            .lineTo(v3[0], v3[1])
            .lineTo(v4[0], v4[1])
            .lineTo(v5[0], v5[1])
            .lineTo(v6[0], v6[1])
            .close()
            .extrude(extrude_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00681547/gpt_generated.stl')
