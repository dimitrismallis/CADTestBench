
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the mountain profile parameters
    total_length = 0.676776  # total base length
    width = 0.20312          # extrusion depth (base width)
    extrude_depth = 0.75     # extrusion amount
    
    # Heights of peaks and troughs
    peak1 = 0.102138         # first (left) mountain peak height
    trough1 = 0.059507       # trough between first and second mountain
    peak2 = 0.135891         # second (center) mountain peak height
    trough2 = 0.05773        # trough between second and third mountain
    peak3 = 0.089704         # third (right) mountain peak height
    
    # X-translation offset
    x_offset = -0.349931
    
    # Define x-positions along the base
    # We have 7 key points: left end, peak1, trough1, peak2, trough2, peak3, right end
    # Distribute them along the total length
    # The base goes from x=0 to x=total_length
    
    # Divide the base into sections proportionally
    # 3 mountains with 2 troughs between them
    # Let's place the peaks and troughs at reasonable x positions
    # Divide total length into 6 equal segments for the 7 points
    
    x0 = 0.0                          # left base start
    x1 = total_length * (1/6)         # peak 1
    x2 = total_length * (2/6)         # trough 1
    x3 = total_length * (3/6)         # peak 2 (center)
    x4 = total_length * (4/6)         # trough 2
    x5 = total_length * (5/6)         # peak 3
    x6 = total_length                 # right base end
    
    # Define the 2D profile points (x, y) for the mountain silhouette
    # Starting from bottom-left, going clockwise (or counter-clockwise for CadQuery)
    profile_points = [
        (x0, 0.0),        # bottom left
        (x6, 0.0),        # bottom right
        (x5, peak3),      # peak 3 (right mountain)
        (x4, trough2),    # trough between peak2 and peak3
        (x3, peak2),      # peak 2 (center mountain)
        (x2, trough1),    # trough between peak1 and peak2
        (x1, peak1),      # peak 1 (left mountain)
        (x0, 0.0),        # back to start
    ]
    
    # Create the 2D wire using polyline and extrude
    result = (
        cq.Workplane("XY")
        .polyline(profile_points)
        .close()
        .extrude(extrude_depth)
    )
    
    # Translate along x-axis
    result = result.translate((x_offset, 0, 0))
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00671898/gpt_generated.stl")