
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    diameter = 0.375
    radius = diameter / 2
    height = 0.691189
    cut_length = 0.208765

    # Create the base cylinder
    cylinder = cq.Workplane("XY").cylinder(height, radius)

    # Define the cutting solid using a polygon/prism that removes ~1/3 of the cylinder
    # The cutting plane goes from one side at the base to a point cut_length from center at the top
    # We'll create a large cutting box/wedge shape

    # The cut starts at x = -radius at z = 0 (base) and goes to x = cut_length at z = height (top)
    # We define the cutting plane by these two lines and create a solid to subtract

    # Create a cutting wedge:
    # At the bottom (z = -height/2 in centered coords), cut from x = -radius
    # At the top (z = +height/2 in centered coords), cut from x = cut_length - radius... 
    # Let's think in terms of the cylinder centered at origin (CadQuery cylinder is centered)

    # The cylinder is centered at z = height/2 when using .cylinder()
    # Actually cq.Workplane("XY").cylinder(height, radius) centers at origin

    # Cutting plane definition:
    # - At z = -height/2 (base): the plane passes through x = 0 (center line)
    # - At z = +height/2 (top): the plane passes through x = cut_length - radius (offset from center)
    # 
    # More precisely: the cut removes material where the plane slices diagonally
    # The plane starts at base (full width on one side) and cuts to cut_length at top

    # Let's define the cutting wedge as a large box tilted, or use a polygon extrusion
    # 
    # The cutting plane passes through:
    # Point A: (radius, 0, -height/2)  - right side at base
    # Point B: (radius, 0, +height/2)  - right side at top  
    # Point C: (cut_length, 0, +height/2) - cut_length from right at top... 
    #
    # Actually let's interpret: cut removes ~1/3, starting at base center going to top offset

    # Simple approach: create a large cutting prism
    # The angled face goes from x=0 at bottom to x=(radius - cut_length) at top
    # i.e., the kept portion at top has width cut_length from the left edge

    # Let's use a large cutting box with a slanted face via loft
    big = radius * 3
    
    # Cutting solid: a prism that covers the right portion of the cylinder
    # At bottom z=-height/2: cut everything to the right of x=0
    # At top z=+height/2: cut everything to the right of x=(radius - cut_length)
    
    # We'll create this as a lofted shape
    bottom_offset = 0.0  # cut line at x=0 at bottom
    top_offset = radius - cut_length  # cut line position at top
    
    # Create cutting solid using vertices
    # Bottom rectangle (large, covering right side from x=bottom_offset)
    # Top rectangle (large, covering right side from x=top_offset)
    
    cutter = (
        cq.Workplane("XY")
        .workplane(offset=-height/2)
        .polyline([
            (bottom_offset, -big),
            (big, -big),
            (big, big),
            (bottom_offset, big),
        ])
        .close()
        .workplane(offset=height)
        .polyline([
            (top_offset, -big),
            (big, -big),
            (big, big),
            (top_offset, big),
        ])
        .close()
        .loft()
    )

    result = cylinder.cut(cutter)

    # Rotate for proper orientation: lay it on its side (rotate 90 degrees around Y axis)

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00036518/gpt_generated.stl")