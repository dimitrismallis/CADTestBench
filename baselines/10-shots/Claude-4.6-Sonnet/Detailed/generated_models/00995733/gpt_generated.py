
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    horiz_length = 0.024896
    vert_length = 0.752339
    extrude_depth = 0.018672
    
    # We'll create an L-shaped profile using a wire/face approach
    # The L-shape: horizontal section goes along X, vertical section goes along Y
    # The vertical section has a slight curve (spline)
    
    # Define the L-shape points:
    # Start at origin, go right (horizontal section), then up (vertical section with curve)
    # We'll give the L some thickness to make it a proper closed profile
    
    thickness = horiz_length * 0.5  # thickness of the arms
    
    # Let's define the L-shape as a closed 2D profile:
    # The L has:
    # - A vertical arm: height = vert_length, width = horiz_length
    # - A horizontal arm: length = horiz_length * 3 (making it visible), height = thickness
    # But per the prompt, horizontal is ~0.024896 and vertical ~0.752339
    
    # Simplified approach: create L-shape with a slight curve on the vertical outer edge
    # using spline points
    
    w = horiz_length       # width of vertical arm / length of horizontal arm
    h = vert_length        # height of vertical arm
    t = horiz_length * 0.4  # thickness of horizontal arm
    
    # L-shape corners (outer profile going clockwise from bottom-left):
    # Bottom-left: (0, 0)
    # Bottom-right of horizontal: (w*2, 0)  -- horizontal arm extends right
    # Top of horizontal arm inner: (w*2, t)
    # Inner corner: (w, t)  -- where horizontal meets vertical
    # Top of vertical arm (inner): (w, h)
    # Top of vertical arm (outer, with curve): (0, h)
    # Back to (0, 0)
    
    # The outer left edge of the vertical section will be a spline (slightly curved)
    
    # Points for the spline on the left (outer) edge of vertical arm
    # from (0, 0) to (0, h) with a slight curve
    spline_pts = [
        (0.0, 0.0),
        (-0.002, h * 0.25),
        (-0.003, h * 0.5),
        (-0.002, h * 0.75),
        (0.0, h),
    ]
    
    # Build the closed wire using edges
    # We'll use the 2D workplane approach with a polygon-like sketch
    
    # Points of the L (non-spline edges):
    p0 = cq.Vector(0, 0, 0)           # bottom-left (start of spline)
    p1 = cq.Vector(w * 2, 0, 0)       # bottom-right
    p2 = cq.Vector(w * 2, t, 0)       # top-right of horizontal arm
    p3 = cq.Vector(w, t, 0)           # inner corner
    p4 = cq.Vector(w, h, 0)           # top-inner of vertical arm
    p5 = cq.Vector(0, h, 0)           # top-outer of vertical arm (end of spline)
    
    # Spline control points (the curved left edge)
    spline_vectors = [cq.Vector(x, y, 0) for x, y in spline_pts]
    
    # Create edges
    e1 = cq.Edge.makeLine(p0, p1)     # bottom horizontal
    e2 = cq.Edge.makeLine(p1, p2)     # right vertical of horizontal arm
    e3 = cq.Edge.makeLine(p2, p3)     # top of horizontal arm
    e4 = cq.Edge.makeLine(p3, p4)     # inner vertical
    e5 = c

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00995733/gpt_generated.stl")