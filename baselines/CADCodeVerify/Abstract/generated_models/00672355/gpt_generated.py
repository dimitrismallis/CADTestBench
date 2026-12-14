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
        cyl_diameter = 40
        cyl_height = 20
    
        rect_width = 0.8 * cyl_diameter  # 4/5 of diameter
        rect_height = 0.1 * rect_width   # 1/10th of width
        rect_extrude = 0.5 * cyl_height # half the cylinder height
    
        # Create base cylinder
        result = (
            cq.Workplane("XY")
            .circle(cyl_diameter / 2)
            .extrude(cyl_height)
        )
    
        # Draw rectangle on top face, centered
        result = (
            result
            .faces(">Z").workplane()
            .center(0, 0)
            .rect(rect_width, rect_height)
            .extrude(rect_extrude)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672355/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672355/gpt_generated.step')
