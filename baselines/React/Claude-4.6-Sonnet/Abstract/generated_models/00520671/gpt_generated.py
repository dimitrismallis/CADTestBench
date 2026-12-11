import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Step 1: Create the first (base) cylinder - large diameter, slight extrusion
        base_cylinder = cq.Workplane("XY").cylinder(height=3, radius=20)
    
        # Step 2: Create the second cylinder in the middle - smaller diameter, taller extrusion
        second_cylinder = cq.Workplane("XY").cylinder(height=15, radius=8)
    
        # Step 3: Union the two cylinders together
        combined = base_cylinder.union(second_cylinder)
    
        # Step 4: Cut a small rectangle on the right side of the second cylinder
        # Position it on the right side (positive X direction) of the second cylinder
        # The rectangle should cut into the right side of the second cylinder
        rect_cut = (
            cq.Workplane("XY")
            .center(14, 0)  # Position to the right of the second cylinder (radius=8, so at x=14 it overlaps)
            .rect(12, 6)
            .extrude(15)
        )
    
        # Cut the rectangle from the combined shape
        result = combined.cut(rect_cut)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520671/gpt_generated.stl')
