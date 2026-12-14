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
        # Main dimensions
        main_height = 100
        main_diameter = 40
    
        # Create main cylinder
        result = cq.Workplane("XY").cylinder(main_height, main_diameter/2)
    
        # Create second cylinder (1/8 height, 1/4 diameter of main)
        second_height = main_height / 8
        second_diameter = main_diameter / 4
    
        # Position it slightly below center (offset by 1/4 of main radius downward)
        offset = main_diameter / 8  # 1/4 of radius = 1/8 of diameter
        result = (
            result
            .faces(">Z")  # Select top face of main cylinder
            .workplane()
            .transformed(offset=(0, -offset, 0))  # Offset downward
            .cylinder(second_height, second_diameter/2)
        )
    
        # Create third cylinder (twice height, 1/2 diameter of second cylinder)
        third_height = second_height * 2
        third_diameter = second_diameter / 2
    
        result = (
            result
            .faces(">Z")  # Select top face of second cylinder
            .workplane()
            .cylinder(third_height, third_diameter/2)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670268/gpt_generated.stl')
