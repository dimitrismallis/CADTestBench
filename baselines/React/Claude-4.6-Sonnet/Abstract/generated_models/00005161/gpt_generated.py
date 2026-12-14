import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # First (big) cylinder parameters
        radius1 = 30      # radius of the big cylinder
        height1 = 40      # height of the big cylinder
    
        # Second cylinder parameters (slightly smaller diameter, larger height)
        radius2 = 22      # slightly smaller radius
        height2 = 70      # larger height than the first cylinder
    
        # Create the first big cylinder centered at origin
        # It spans from z = -height1/2 to z = height1/2
        first_cylinder = cq.Workplane("XY").cylinder(height1, radius1)
    
        # The base (bottom) of the first cylinder is at z = -height1/2
        # The second cylinder should be connected to the center of the first cylinder's base
        # and extend downward from there
        # Second cylinder center will be at z = -height1/2 - height2/2
    
        second_cylinder = (
            cq.Workplane("XY")
            .workplane(offset=-(height1 / 2 + height2 / 2))
            .cylinder(height2, radius2)
        )
    
        # Combine both cylinders
        result = first_cylinder.union(second_cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00005161/gpt_generated.stl')
