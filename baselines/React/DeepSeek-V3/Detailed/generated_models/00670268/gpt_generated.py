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
        main_height = 0.75
        main_diameter = 0.470339
        main_radius = main_diameter / 2
    
        # Second cylinder dimensions (1/8 height, 1/4 diameter of main)
        second_height = 0.082627
        second_diameter = 0.152542
        second_radius = second_diameter / 2
    
        # Third cylinder dimensions (2x height, 1/2 diameter of second)
        third_height = 0.190678
        third_diameter = 0.075981
        third_radius = third_diameter / 2
    
        # Offset/padding from edge
        padding = 0.247881
    
        # Calculate offset position for second cylinder
        offset_distance = main_radius - second_radius - padding
    
        # Create main cylinder
        main_cyl = cq.Workplane("XY").cylinder(main_height, main_radius)
    
        # Add second cylinder offset from center on BOTTOM face
        assembly = (
            main_cyl
            .faces("<Z")  # Changed from ">Z" to "<Z" for bottom face
            .workplane()
            .center(offset_distance, 0)
            .cylinder(second_height, second_radius)
        )
    
        # Add third cylinder concentric with second cylinder
        assembly = (
            assembly
            .faces("<Z")  # Changed to match second cylinder's face
            .workplane(offset=-second_height)  # Negative offset to go downward
            .cylinder(third_height, third_radius)
        )
    
        # Rotate entire assembly by -90 degrees around Y-axis
        final_result = assembly.rotate((0,0,0), (0,1,0), -90)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670268/gpt_generated.stl')
