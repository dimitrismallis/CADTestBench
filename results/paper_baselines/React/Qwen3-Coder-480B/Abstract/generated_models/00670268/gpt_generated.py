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
        # Define parameters for the main cylinder
        main_height = 80.0
        main_diameter = 40.0
        main_radius = main_diameter / 2
    
        # Calculate parameters for the second cylinder (1/8 height, 1/4 diameter of first)
        second_height = main_height / 8  # 10.0
        second_diameter = main_diameter / 4  # 10.0
        second_radius = second_diameter / 2  # 5.0
    
        # Calculate parameters for the third cylinder (twice height, half diameter of second)
        third_height = second_height * 2  # 20.0
        third_diameter = second_diameter / 2  # 5.0
        third_radius = third_diameter / 2  # 2.5
    
        # Create the main cylinder
        result = cq.Workplane("XY").cylinder(main_height, main_radius)
    
        # Add the second cylinder protruding from the bottom face, slightly below center
        second_cylinder = cq.Workplane("XY", origin=(0, -main_radius/4, -second_height/2)) \
            .cylinder(second_height, second_radius)
    
        # Combine the main cylinder with the second cylinder
        result = result.union(second_cylinder)
    
        # Add the third cylinder protruding outward from the second cylinder
        # The second cylinder extends from z=-second_height to z=0, so its end is at z=-second_height
        # The third cylinder should extend further down (in -Z direction)
        third_cylinder = cq.Workplane("XY", origin=(0, -main_radius/4, -second_height - third_height/2)) \
            .cylinder(third_height, third_radius)
    
        # Combine everything
        result = result.union(third_cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670268/gpt_generated.stl')
