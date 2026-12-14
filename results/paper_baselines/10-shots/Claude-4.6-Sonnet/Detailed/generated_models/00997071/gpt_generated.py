
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    main_length = 0.636792
    main_width = 0.56638
    height = 0.099057
    
    # Tab dimensions
    tab_extra = 0.113207
    tab_length = main_length + tab_extra * 2  # extends on both sides in X
    tab_width = 0.141509
    
    # Hole diameter
    hole_diameter = 0.318396
    
    # Create the main rectangle centered at origin
    main_rect = (
        cq.Workplane("XY")
        .rect(main_length, main_width)
    )
    
    # The two smaller rectangles are positioned symmetrically on either side
    # of the main rectangle, connected at the center of its longer edges (top and bottom in Y).
    # "Longer edges" are the ones along X (length = 0.636792).
    # The tabs connect at the center of the longer edges, so they extend in the Y direction.
    # Each tab is centered at y = +(main_width/2 + tab_width/2) and y = -(main_width/2 + tab_width/2)
    
    tab_y_offset = main_width / 2 + tab_width / 2
    
    # Build the combined profile using a union of rectangles
    # We'll use the sketch approach with polyline or just union boxes
    
    main_box = (
        cq.Workplane("XY")
        .box(main_length, main_width, height)
    )
    
    # Top tab
    top_tab = (
        cq.Workplane("XY")
        .center(0, tab_y_offset)
        .box(tab_length, tab_width, height)
    )
    
    # Bottom tab
    bottom_tab = (
        cq.Workplane("XY")
        .center(0, -tab_y_offset)
        .box(tab_length, tab_width, height)
    )
    
    # Union all parts
    result = main_box.union(top_tab).union(bottom_tab)
    
    # Cut circular hole through center
    result = (
        result
        .faces(">Z").workplane()
        .hole(hole_diameter)
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997071/gpt_generated.stl")