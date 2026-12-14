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
        # Cylinder parameters
        cyl_height = 1.5
        cyl_diam = 0.6
        cyl_radius = cyl_diam / 2
    
        # Cutout box parameters
        cut_length = 0.235  # along X (about 1/4th diameter)
        cut_width = cyl_diam  # along Y (same as cylinder)
        cut_height = 0.292  # along Z (about 1/5th height)
    
        # Create the main cylinder
        cyl = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # Position the box so its top face is flush with the top of the cylinder
        # The box is centered along Y, and along X
        # The box's Z position: its top at Z = +cyl_height/2, so its center is at Z = cyl_height/2 - cut_height/2
        box_center_z = (cyl_height / 2) - (cut_height / 2)
        cut_box = (
            cq.Workplane("XY")
            .box(cut_length, cut_width, cut_height, centered=(True, True, False))
            .translate((0, 0, box_center_z))
        )
    
        # Subtract the box from the cylinder
        result = cyl.cut(cut_box)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00001615/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00001615/gpt_generated.step')
