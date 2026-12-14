
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    col_width = 0.416667   # width of each upright column
    horiz_thickness = 0.083333  # thickness of horizontal section
    extrude_height = 0.475
    hole_dia = 0.1375
    
    # Total width of the U-shape
    # The U consists of: left column + horizontal gap + right column
    # Let's define the overall width and height of the U-shape
    # The U-shape (upside-down table cross-section):
    # - Two vertical columns on the sides (each col_width wide)
    # - A horizontal bar connecting them at the top (thickness = horiz_thickness)
    # - Open at the bottom
    
    # Let's set overall dimensions:
    # Total width = col_width + some inner gap + col_width
    # For a symmetric U, let's say inner width = col_width (same as column width)
    inner_width = col_width
    total_width = col_width + inner_width + col_width  # = 3 * col_width
    
    # Total height of the U cross-section
    # Column height (vertical part) + horizontal bar thickness
    col_height = col_width  # make columns square in cross-section
    total_height = col_height + horiz_thickness
    
    # Build the U-shaped profile as a closed wire
    # Coordinates (starting from bottom-left, going clockwise):
    # The U opens downward (upside-down table), so:
    # Bottom is open, top has the horizontal bar
    
    # Let's place the profile centered at origin
    hw = total_width / 2.0
    hh = total_height / 2.0
    
    # U-shape points (upside-down U = ∩ shape):
    # Bottom-left outer -> bottom-right outer -> up right column -> 
    # across top bar -> down left column -> back to start
    
    # Actually for an upside-down table (∩ shape):
    # The horizontal bar is at the top, columns hang down
    
    x0 = -hw
    x1 = -hw + col_width
    x2 = hw - col_width
    x3 = hw
    
    y_bottom = -hh
    y_top = hh
    y_inner = y_top - horiz_thickness  # bottom of horizontal bar
    
    # Points for the ∩ profile (closed polygon):
    pts = [
        (x0, y_bottom),   # bottom-left outer
        (x3, y_bottom),   # bottom-right outer
        (x3, y_top),      # top-right outer
        (x0, y_top),      # top-left outer
        (x0, y_inner),    # step down left
        (x1, y_inner),    # inner top-left
        (x1, y_bottom),   # inner bottom-left (but this creates solid columns)
        (x2, y_bottom),   # inner bottom-right
        (x2, y_inner),    # inner top-right
        (x3, y_inner),    # step - wait, need to reconsider
    ]
    
    # Let me redo this more carefully
    # ∩ shape cross-section:
    # Outer rectangle minus inner rectangle at bottom
    # 
    #  ___________
    # |           |   <- top bar (horiz_thickness tall)
    # |_|       |_|   <- columns (col_height tall, col_width wide)
    #
    # Points going counterclockwise (for CadQuery):
    
    pts = [
        (x0, y_bottom),    # 0: outer bottom-left
        (x1, y_bottom),    # 1: inner bottom-left  
        (x1, y_inner),     # 2: inner top-left (bottom of bar)
        (x2, y_inner),     # 3: inner top-right (bottom of bar)
        (x2, y_bottom),    #

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00996001/gpt_generated.stl")