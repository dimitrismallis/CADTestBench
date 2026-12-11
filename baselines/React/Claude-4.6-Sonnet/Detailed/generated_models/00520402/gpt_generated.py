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
        height = 0.75
        outer_radius = 0.078575 / 2  # 0.0392875
        inner_radius = 0.058318 / 2  # 0.029159
        semi_circle_radius = 0.078654 / 2  # 0.039327
    
        # Create the hollow cylinder (tube)
        hollow_cylinder = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .circle(inner_radius)
            .extrude(height)
        )
    
        # Create a semi-circular cutting tool
        # The semi-circle cuts from the middle of the cylinder height
        mid_z = height / 2
    
        # Build semi-circle profile in XZ plane at mid height
        # Arc from (-r, 0) through (0, r) to (r, 0), then close with a straight line
        # In XZ plane: X is horizontal, Z is vertical (but here we use it as the "up" direction)
        # We'll work in XY plane and then position it
    
        # Create semi-circle profile: 
        # Start at (-r, 0), arc through (0, r), end at (r, 0), close back
        semi_cut = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(0, 0, mid_z), rotate=cq.Vector(90, 0, 0))
            .moveTo(-semi_circle_radius, 0)
            .threePointArc((0, semi_circle_radius), (semi_circle_radius, 0))
            .close()
            .extrude(outer_radius * 4, both=True)
        )
    
        # Cut the semi-circular shape from the hollow cylinder
        result = hollow_cylinder.cut(semi_cut)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520402/gpt_generated.stl')
