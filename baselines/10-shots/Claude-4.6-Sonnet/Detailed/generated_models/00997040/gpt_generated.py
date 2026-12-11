
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_length = 0.75
    rect_height = 0.0018
    
    sq1_side = 0.021
    sq2_side = 0.0192
    
    extrude_depth = 0.84
    
    # Build the side profile as a closed 2D shape
    # The profile is built in the XY plane, extruded in Z
    
    # Let's define the vertices of the closed profile:
    # Start from bottom-left of the thin rectangle and go clockwise
    
    # Thin rectangle:
    # Bottom-left: (0, 0)
    # Bottom-right: (rect_length, 0)
    # Top-right: (rect_length, rect_height)
    # Top-left: (0, rect_height)
    
    # Square 1 (sq1_side = 0.021):
    # Bottom-right corner aligns with top-right corner of rectangle: (rect_length, rect_height)
    # Bottom-left corner aligns with vertical line through center of rectangle: (rect_length/2, rect_height)
    # So sq1 bottom-left: (rect_length - sq1_side, rect_height) = (rect_length/2, rect_height)
    # Check: rect_length - sq1_side = 0.75 - 0.021 = 0.729, but rect_length/2 = 0.375
    # These don't match, so let's re-read:
    # "bottom left corner aligns with the vertical line through the center of the rectangle"
    # Center of rectangle x = rect_length/2 = 0.375
    # So sq1 bottom-left x = 0.375, bottom-right x = 0.375 + sq1_side = 0.396
    # But "bottom right corner aligns with top right corner of rectangle" means x = rect_length = 0.75
    # That's contradictory unless sq1_side = rect_length/2 = 0.375... but sq1_side = 0.021
    # 
    # Re-reading: sq1_side = "about half the width of the rectangle" where width = 0.042
    # So sq1_side ≈ 0.021, and the rectangle width (height) = 0.042? But rect_height = 0.0018...
    # The "width" here might refer to the height dimension = 0.042 units
    # Let me re-read: "minimal height of 0.0018 units (approximately 1/20th of the width, which is 0.042 units)"
    # So the width of the rectangle = 0.042 (this is the height/short dimension)
    # Wait, that's confusing. Let me re-interpret:
    # rect_length = 0.75 (long dimension)
    # rect_height = 0.042 (short dimension, the "width" mentioned)
    # 0.0018 ≈ 1/20 * 0.042? No, 0.042/20 = 0.0021, not 0.0018
    # 
    # Let me just use the numbers as given and interpret geometrically:
    # rect_length = 0.75, rect_height = 0.0018 (but described as ~1/20 of 0.042)
    # Actually maybe rect_height = 0.042 and 0.0018 is something else
    # 
    # Let me re-read more carefully:
    # "thin rectangle with a length of 0.75 units and a minimal height of 0.0018 units 
    #  (approximately 1/20th of the width, which is 0.042 units)"
    # So width = 0.042, height = 0.0018 ≈ 0.042/20 = 0.0021 (close enough)
    # But then what is 0.75? The length (depth into page / extrusion direction?)
    # 
    # I

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997040/gpt_generated.stl")