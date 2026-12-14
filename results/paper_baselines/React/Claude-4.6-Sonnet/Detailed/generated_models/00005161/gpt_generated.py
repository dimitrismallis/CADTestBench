import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # First cylinder: diameter 0.38527, height 0.256849
        # Placed with base at z=0, extending upward to z=0.256849
        radius1 = 0.38527 / 2
        height1 = 0.256849
    
        # Second cylinder: diameter 0.256849, height 0.493151
        # Connected to the center of the first cylinder's base (z=0)
        # Extends downward from z=0 to z=-0.493151
        radius2 = 0.256849 / 2
        height2 = 0.493151
    
        # Create first cylinder (base at z=0, top at z=height1)
        cyl1 = (
            cq.Workplane("XY")
            .cylinder(height1, radius1, centered=(True, True, False))
        )
    
        # Create second cylinder (top at z=0, base at z=-height2)
        cyl2 = (
            cq.Workplane("XY")
            .cylinder(height2, radius2, centered=(True, True, False))
            .translate((0, 0, -height2))
        )
    
        # Union the two cylinders
        result = cyl1.union(cyl2)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00005161/gpt_generated.stl')
