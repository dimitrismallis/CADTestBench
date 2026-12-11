
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main square dimensions
    sq_length = 1.1056   # X dimension
    sq_width = 1.22951   # Y dimension

    # Small rectangle dimensions
    rect_length = 1.76342  # Y dimension (vertical, along the edge)
    rect_width = 0.368852  # X dimension (horizontal, protrusion)
    # Note: "height of each rectangle is twice its width" -> extrusion depth = 2 * rect_width
    # But the extrusion depth is given as 0.122951, so "height" here refers to the Z extrusion
    # Actually re-reading: "The height of each rectangle is twice its width" - this seems to 
    # describe the rectangle itself. rect_length = 1.76342, rect_width = 0.368852
    # 1.76342 / 0.368852 ≈ 4.78, not 2x. Let me re-read.
    # "length of 1.76342 units and a width of 0.368852 units. The height of each rectangle is twice its width"
    # Height (Z) = 2 * width = 2 * 0.368852 = 0.737704? But extrusion is 0.122951...
    # I think "height" here means the Y dimension of the rectangle in the 2D sketch context
    # and the given dimensions already define the rectangle. Let's just use the given values.
    
    # The rectangles protrude outward from left and right edges of the square
    # Left edge: centered at (-sq_length/2, 0), protrudes in -X direction
    # Right edge: centered at (sq_length/2, 0), protrudes in +X direction
    
    # Rectangle protrusion amount in X
    rect_protrusion = rect_width  # how far it sticks out
    
    # Build the profile as a closed wire using polyline
    # The shape is a cross-like profile:
    # Main square: x from -sq_length/2 to sq_length/2, y from -sq_width/2 to sq_width/2
    # Left protrusion: x from -sq_length/2 - rect_protrusion to -sq_length/2
    #                  y from -rect_length/2 to rect_length/2
    # Right protrusion: x from sq_length/2 to sq_length/2 + rect_protrusion
    #                   y from -rect_length/2 to rect_length/2
    
    half_sq_x = sq_length / 2
    half_sq_y = sq_width / 2
    half_rect_y = rect_length / 2
    
    # Trace the outline clockwise starting from bottom-left of main square
    # Going around the perimeter including the left and right protrusions
    
    pts = [
        # Bottom-left corner of main square
        (-half_sq_x, -half_sq_y),
        # Bottom-right corner of main square
        (half_sq_x, -half_sq_y),
        # Right side: go up to where right protrusion starts (bottom)
        (half_sq_x, -half_rect_y),
        # Right protrusion bottom-right
        (half_sq_x + rect_protrusion, -half_rect_y),
        # Right protrusion top-right
        (half_sq_x + rect_protrusion, half_rect_y),
        # Right protrusion top-left (back to main square right edge)
        (half_sq_x, half_rect_y),
        # Continue up right edge to top-right corner
        (half_sq_x, half_sq_y),
        # Top-left corner
        (-half_sq_x, half_sq_y),
        # Left side: go down to where left protrusion starts (top)
        (-half_sq_x, half_rect_y),
        # Left protrusion top-left
        (-half_sq_x - rect_

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997065/gpt_generated.stl")