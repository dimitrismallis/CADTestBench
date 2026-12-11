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
        # Define parameters
        large_diameter = 0.059646
        large_height = 0.750036
    
        small_diameter = large_diameter / 2  # 0.029823
        small_height = large_height * 5      # 3.75018
    
        # Create the large cylinder
        large_cylinder = cq.Workplane("XY").cylinder(large_height, large_diameter/2)
    
        # Create the small cylinder and position it at the bottom of the large one
        # The large cylinder is centered, so its bottom is at -large_height/2
        # Position the small cylinder so its center is at -large_height/2 - small_height/2
        small_cylinder = (
            cq.Workplane("XY")
            .workplane(offset=-large_height/2 - small_height/2)
            .cylinder(small_height, small_diameter/2)
        )
    
        # Combine both cylinders
        result = large_cylinder.union(small_cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00521217/gpt_generated.stl')
