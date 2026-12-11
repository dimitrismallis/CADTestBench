import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        L = 60.0   # length of rectangle (longer dimension)
        W = 30.0   # width of rectangle (shorter dimension)
        H = 10.0   # extrusion height
    
        # Semi-hexagon parameters
        # Base length = 2/3 * L, starting at one end (x=0)
        base_len = (2.0 / 3.0) * L   # = 40.0
        s = base_len / 2.0            # side length of hexagon = 20.0
        hex_height = s * math.sqrt(3) / 2.0  # height of semi-hexagon = 10*sqrt(3)
    
        # Semi-hexagon vertices (protruding upward from top edge of rectangle)
        # Base from (0, W) to (2s, W) = (0, W) to (base_len, W)
        # Upper-left: (s/2, W + hex_height)
        # Upper-right: (3s/2, W + hex_height)
    
        p0 = (0, 0)                          # bottom-left of rectangle
        p1 = (L, 0)                          # bottom-right of rectangle
        p2 = (L, W)                          # top-right of rectangle
        p3 = (base_len, W)                   # right end of semi-hex base
        p4 = (3 * s / 2, W + hex_height)    # upper-right of semi-hex = (30, W + hex_height)
        p5 = (s / 2, W + hex_height)        # upper-left of semi-hex = (10, W + hex_height)
        p6 = (0, W)                          # left end of semi-hex base = top-left of rectangle
    
        # Build the profile as a closed wire using lineTo
        result = (
            cq.Workplane("XY")
            .moveTo(p0[0], p0[1])
            .lineTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .lineTo(p3[0], p3[1])
            .lineTo(p4[0], p4[1])
            .lineTo(p5[0], p5[1])
            .lineTo(p6[0], p6[1])
            .close()
            .extrude(H)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00996368/gpt_generated.stl')
