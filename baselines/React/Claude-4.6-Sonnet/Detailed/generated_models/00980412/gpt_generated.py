import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        base = 0.037173
        height = 0.759401
        thickness_3d = 0.015931
        wall_thickness = 0.003  # wall thickness for the hollow frame
    
        # Right-angled triangle vertices:
        # Right angle at (0, 0), base along X, height along Y
        p0 = (0.0, 0.0)           # right angle corner
        p1 = (base, 0.0)          # end of base
        p2 = (0.0, height)        # top of height
    
        # Create outer triangle wire
        outer = (
            cq.Workplane("XY")
            .moveTo(p0[0], p0[1])
            .lineTo(p1[0], p1[1])
            .lineTo(p2[0], p2[1])
            .close()
        )
    
        # Create inner triangle (offset inward)
        # For a right-angled triangle, inset each edge by wall_thickness
        # The inset triangle vertices:
        # Right angle corner: move diagonally inward by wall_thickness
        # For the right angle corner (at origin), inset is (+wt, +wt)
        wt = wall_thickness
    
        # Compute inset triangle
        # Edge 1: bottom edge (y=0), normal points up (+Y), inset by wt in +Y
        # Edge 2: left edge (x=0), normal points right (+X), inset by wt in +X
        # Edge 3: hypotenuse, normal points inward
    
        # Hypotenuse direction: from p1 to p2
        hx = p2[0] - p1[0]  # -base
        hy = p2[1] - p1[1]  # height
        hlen = math.sqrt(hx**2 + hy**2)
        # Inward normal of hypotenuse (pointing toward origin side)
        # Normal to (hx, hy) is (-hy, hx) or (hy, -hx)
        # The inward normal should point toward origin
        nx = -hy / hlen  # = -height/hlen
        ny = hx / hlen   # = -base/hlen
        # Check: at midpoint of hypotenuse, inward normal should point toward origin
        # midpoint = (base/2, height/2), normal direction should have negative x and negative y components
        # nx = -height/hlen (negative), ny = -base/hlen (negative) -- yes, correct
    
        # Inner triangle vertices by intersecting inset lines:
        # Line 1 (bottom, y=wt): y = wt
        # Line 2 (left, x=wt): x = wt
        # Line 3 (hypotenuse inset): nx*(x - p1[0]) + ny*(y - p1[1]) = wt
        #   => nx*x + ny*y = nx*p1[0] + ny*p1[1] + wt
        #   => nx*x + ny*y = nx*base + wt  (since p1[1]=0)
    
        # Inner corner at right angle: intersection of x=wt and y=wt
        i0 = (wt, wt)
    
        # Inner corner at base end: intersection of y=wt and hypotenuse inset line
        # nx*x + ny*wt = nx*base + wt
        # nx*x = nx*base + wt - ny*wt
        # x = base + (wt - ny*wt)/nx = base + wt*(1 - ny)/nx
        i1_x = base + wt * (1 - ny) / nx
        i1 = (i1_x, wt)
    
        # Inner corner at top: intersection of x=wt and hypotenuse inset line
        # nx*wt + ny*y = nx*base + wt
        # ny*y = nx*base + wt - nx*wt = nx*(base - wt) + wt
        # y = (nx*(base - wt) + wt) / ny
        i2_y = (nx * (base - wt) + wt) / ny
        i2 = (wt, i2_y)
    
        # Create the hollow triangle using Sketch API
        # Outer face minus inner face
        sketch = (
            cq.Sketch()
            .polygon([p0, p1, p2], mode="a")
            .reset()
            .polygon([i0, i1, i2], mode="s")
        )
    
        result = cq.Workplane("XY").placeSketch(sketch).extrude(thickness_3d)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00980412/gpt_generated.stl')
