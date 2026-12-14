import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the cylinder
        cylinder = cq.Workplane("XY").cylinder(0.468766, 1.31858 / 2)
    
        # The cylinder is centered at origin by default, so it goes from z=-0.234383 to z=0.234383
        # Top of cylinder is at z = 0.468766/2 = 0.234383
        top_of_cylinder = 0.468766 / 2
    
        # Create the rectangular prism centered at (0, 0) on top of the cylinder
        # The prism bottom should be at top_of_cylinder, so center is at top_of_cylinder + 0.075/2
        prism_center_z = top_of_cylinder + 0.075 / 2
    
        rect_prism = (
            cq.Workplane("XY")
            .workplane(offset=prism_center_z)
            .box(1.5, 0.1875, 0.075, centered=True)
        )
    
        # Combine both shapes
        result = cylinder.union(rect_prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00019015/gpt_generated.stl')
