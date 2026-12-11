import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions for the rectangular prism
        width = 20.0
        length = 2 * width   # 40mm
        height = 10.0
    
        # Cylinder dimensions: 1/4 the size of the rectangular prism
        cyl_radius = width / 4       # 5mm radius
        cyl_height = height / 4      # 2.5mm height
    
        # Spacing: place cylinders symmetrically along the length axis
        # Each cylinder center at ±(length/4) from center = ±10mm
        cyl_offset = length / 4      # 10mm from center
    
        # Create the rectangular prism centered at origin
        block = cq.Workplane("XY").box(length, width, height)
    
        # The bottom face of the box is at z = -height/2 = -5
        # Cylinders hang below the bottom face
        bottom_z = -height / 2
    
        # Create first cylinder (at -cyl_offset along X)
        cyl1 = (
            cq.Workplane("XY", origin=(-cyl_offset, 0, bottom_z))
            .circle(cyl_radius)
            .extrude(-cyl_height)  # extrude downward (negative Z)
        )
    
        # Create second cylinder (at +cyl_offset along X)
        cyl2 = (
            cq.Workplane("XY", origin=(cyl_offset, 0, bottom_z))
            .circle(cyl_radius)
            .extrude(-cyl_height)  # extrude downward (negative Z)
        )
    
        # Combine all parts
        result = block.union(cyl1).union(cyl2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520321/gpt_generated.stl')
