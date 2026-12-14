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
        width = 20.0        # width of rectangle
        length = 100.0      # length ≈ 5 × width (5 × 20 = 100)
        rect_height = 10.0  # extrusion height of rectangle
    
        cyl_radius = width / 3.0   # ≈ 6.67mm, approximately 1/3 of width
        cyl_height = rect_height   # same height as rectangle
    
        # The extruded rectangle is centered at origin in X and Y,
        # and extends from Z=0 to Z=rect_height (centered=False in Z)
        # So: X from -50 to +50, Y from -10 to +10, Z from 0 to 10
    
        # Cylinder placed on the +X side, very close to the edge (x = +50)
        # Cylinder center at x = length/2 = 50 (right at the edge)
        cyl_x = length / 2.0
        cyl_y = 0.0
    
        # Build the rectangle base
        base = (
            cq.Workplane("XY")
            .box(length, width, rect_height, centered=(True, True, False))
        )
    
        # Build the cylinder at the edge
        cyl = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(cyl_x, cyl_y, 0))
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # Union them together
        result = base.union(cyl)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00009998/gpt_generated.stl')
