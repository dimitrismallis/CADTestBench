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
        # Parameters for the main cylinder
        main_d = 40.0
        main_h = 100.0
    
        # Second cylinder: 1/4 diameter, 1/8 height of main, offset slightly below center
        cyl2_d = main_d / 4
        cyl2_h = main_h / 8
        cyl2_offset_y = -main_d * 0.15  # 15% below center
    
        # Third cylinder: 1/2 diameter, 2x height of second, concentric with second
        cyl3_d = cyl2_d / 2
        cyl3_h = cyl2_h * 2
    
        # Create main cylinder
        result = cq.Workplane("XY").cylinder(main_h, main_d / 2)
    
        # Add second cylinder, protruding from bottom face, offset in Y
        result = (
            result
            .faces("<Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, cyl2_offset_y)
            .circle(cyl2_d / 2)
            .extrude(cyl2_h)
        )
    
        # Add third cylinder, concentric with second, protruding from its top
        # The base of the third cylinder is at the top of the second cylinder
        result = (
            result
            .faces(">Z")  # top of the second cylinder just added
            .workplane(centerOption="CenterOfMass")
            .circle(cyl3_d / 2)
            .extrude(cyl3_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670268/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670268/gpt_generated.step')
