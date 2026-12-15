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
        large_diameter = 0.059646
        large_radius = large_diameter / 2  # 0.029823
        large_height = 0.750036
    
        small_diameter = large_diameter / 2  # 0.029823
        small_radius = small_diameter / 2    # 0.0149115
        small_height = large_height * 5      # 3.75018
    
        # Create the large cylinder centered at origin on XY plane
        # It extends from z=0 to z=large_height (centered=False in Z)
        large_cylinder = (
            cq.Workplane("XY")
            .cylinder(large_height, large_radius, centered=(True, True, False))
        )
    
        # Create the small cylinder at the bottom of the large cylinder
        # It extends downward from z=0, so from z=0 to z=-small_height
        small_cylinder = (
            cq.Workplane("XY")
            .cylinder(small_height, small_radius, centered=(True, True, False))
            .translate((0, 0, -small_height))
        )
    
        # Combine both cylinders
        result = large_cylinder.union(small_cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00521217/gpt_generated.stl')
