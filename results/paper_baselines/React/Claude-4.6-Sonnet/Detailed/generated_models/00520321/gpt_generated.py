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
        # Parameters
        length = 1.23418
        width = 0.617188
        height = 0.75
    
        cyl_height = 0.140625
        cyl_diameter = 0.380469
        cyl_radius = cyl_diameter / 2  # 0.190234
    
        padding = 0.118359
    
        # Cylinder center X positions (symmetric about center)
        # padding from edge of length means: edge is at ±length/2
        # cylinder edge is at cylinder_center_x ± radius
        # so cylinder_center_x = ±(length/2 - padding - radius)
        cyl_x = length / 2 - padding - cyl_radius
        # cyl_x = 0.61709 - 0.118359 - 0.190234 = 0.308497
    
        # Cylinders are at the bottom of the prism
        # Prism bottom face is at z = -height/2 = -0.375
        # Cylinders hang below, so their top is at z = -height/2
        # Cylinder center z = -height/2 - cyl_height/2
        cyl_z = -height / 2 - cyl_height / 2
    
        # Create the rectangular prism (centered at origin)
        prism = cq.Workplane("XY").box(length, width, height)
    
        # Create cylinder 1 (positive x side)
        cyl1 = (
            cq.Workplane("XY")
            .center(cyl_x, 0)
            .workplane(offset=cyl_z - cyl_height/2)
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # Create cylinder 2 (negative x side)
        cyl2 = (
            cq.Workplane("XY")
            .center(-cyl_x, 0)
            .workplane(offset=cyl_z - cyl_height/2)
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # Combine all parts
        result = prism.union(cyl1).union(cyl2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520321/gpt_generated.stl')
