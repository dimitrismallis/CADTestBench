import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Main rectangle (centered at origin)
    main_len = 1.1056
    main_wid = 2.5  # Increased width to be noticeably longer than length

    # Protruding rectangles
    rect_len = 1.76342
    rect_wid = 0.368852
    rect_height = 2 * rect_wid  # 0.737704

    # Calculate centers for left and right rectangles
    left_center_x = -main_len/2 - rect_len/2
    right_center_x = main_len/2 + rect_len/2

    # Start a 2D sketch on the XY plane
    wp = (
        cq.Workplane("XY")
        # Main rectangle
        .rect(main_len, main_wid)
        # Left protruding rectangle
        .pushPoints([(left_center_x, 0)])
        .rect(rect_len, rect_height)
        # Right protruding rectangle
        .pushPoints([(right_center_x, 0)])
        .rect(rect_len, rect_height)
        # Combine all into a single wire and extrude
        .consolidateWires()
        .extrude(0.122951)
    )
    return wp

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997065/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997065/gpt_generated.step')