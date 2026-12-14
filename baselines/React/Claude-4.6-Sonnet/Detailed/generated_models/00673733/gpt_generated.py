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
        width = 0.75          # height/length of cylinder along its axis
        diameter = 0.249945   # diameter of cylinders
        radius = diameter / 2  # = 0.124972
        z_offset = 0.125404   # translation offset for second cylinder
    
        # Create first cylinder - oriented along Y axis (width along Y)
        # Using cylinder with axis along Y
        cyl1 = cq.Workplane("XZ").circle(radius).extrude(width)
        # This extrudes along Y, centered... let me use a different approach
    
        # Create cylinder 1: axis along Y, centered at origin
        cyl1 = (
            cq.Workplane("XZ")
            .circle(radius)
            .extrude(width, both=True)
        )
    
        # Create cylinder 2: same but translated by z_offset along Z (world Z)
        # In the context of the crescent, the offset should be perpendicular to cylinder axis
        # to create a crescent cross-section
        cyl2 = (
            cq.Workplane("XZ", origin=(0, 0, z_offset))
            .circle(radius)
            .extrude(width, both=True)
        )
    
        # Subtract cyl2 from cyl1 to form crescent
        crescent = cyl1.cut(cyl2)
    
        # Translate by half width in negative Y direction
        crescent = crescent.translate((0, -width / 2, 0))
    
        return crescent
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00673733/gpt_generated.stl')
