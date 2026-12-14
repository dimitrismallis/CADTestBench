import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        # First cylinder (bottom)
        d1 = 40.0   # diameter
        h1 = 30.0   # height
    
        # Second cylinder (middle) - same height, smaller diameter
        d2 = 25.0   # diameter (smaller than first)
        h2 = 30.0   # height (same as first)
    
        # Third cylinder (top) - shorter height, larger diameter relative to first two
        d3 = 55.0   # diameter (larger than first two)
        h3 = 15.0   # height (shorter than first two)
    
        # Small cutout diameter
        d_cut = 6.0
    
        # Total height for the cutout
        total_height = h1 + h2 + h3
    
        # Build first cylinder (bottom), centered at origin in XY, from z=0 to z=h1
        cyl1 = cq.Workplane("XY").cylinder(h1, d1/2)
    
        # Build second cylinder (middle), from z=h1 to z=h1+h2
        cyl2 = cq.Workplane("XY", origin=(0, 0, h1)).cylinder(h2, d2/2)
    
        # Build third cylinder (top), from z=h1+h2 to z=h1+h2+h3
        cyl3 = cq.Workplane("XY", origin=(0, 0, h1 + h2)).cylinder(h3, d3/2)
    
        # Union all three cylinders
        # Note: cylinder() centers the cylinder at the workplane origin by default
        # So cyl1 spans from -h1/2 to +h1/2 in Z
        # Let me reconsider placement
    
        # Actually, cylinder() in CadQuery centers the cylinder at the workplane origin
        # So I need to offset properly
    
        # First cylinder: centered at z = h1/2, spans 0 to h1
        cyl1 = cq.Workplane("XY", origin=(0, 0, h1/2)).cylinder(h1, d1/2)
    
        # Second cylinder: centered at z = h1 + h2/2, spans h1 to h1+h2
        cyl2 = cq.Workplane("XY", origin=(0, 0, h1 + h2/2)).cylinder(h2, d2/2)
    
        # Third cylinder: centered at z = h1+h2 + h3/2, spans h1+h2 to h1+h2+h3
        cyl3 = cq.Workplane("XY", origin=(0, 0, h1 + h2 + h3/2)).cylinder(h3, d3/2)
    
        # Union all cylinders
        combined = cyl1.union(cyl2).union(cyl3)
    
        # Create the cutout - a small cylinder through all three, centered at x=0, y=0
        # spanning from z=0 to z=total_height
        cutout = cq.Workplane("XY", origin=(0, 0, total_height/2)).cylinder(total_height, d_cut/2)
    
        # Cut the hole through all cylinders
        result = combined.cut(cutout)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00003763/gpt_generated.stl')
