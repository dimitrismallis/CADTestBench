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
        # Create a hollow cylinder
        # Outer cylinder
        outer_cylinder = cq.Workplane("XY").circle(15).extrude(100)
    
        # Inner cylinder to make it hollow
        inner_cylinder = cq.Workplane("XY").circle(10).extrude(100)
    
        # Subtract inner from outer to create hollow cylinder
        hollow_cylinder = outer_cylinder.cut(inner_cylinder)
    
        # Create a semi-circular cut in the middle
        # Position workplane at the middle of the cylinder (z=50)
        # Create a semi-circle using threePointArc
        semi_circle_profile = (
            cq.Workplane("XZ", origin=(0, 0, 50))
            .moveTo(15, 0)
            .threePointArc((0, 15), (-15, 0))
            .close()
            .extrude(20, both=True)  # Extrude in both Y directions
        )
    
        # Cut the semi-circle from the hollow cylinder
        result = hollow_cylinder.cut(semi_circle_profile)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520402/gpt_generated.stl')
