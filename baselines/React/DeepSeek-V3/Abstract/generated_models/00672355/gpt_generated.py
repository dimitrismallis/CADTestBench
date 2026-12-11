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
        cylinder_diameter = 20  # mm
        cylinder_height = 10    # mm
        rect_width = cylinder_diameter * 0.8  # 4/5th of diameter
        rect_height = rect_width * 0.1  # 1/10th of width
        rect_extrude_height = cylinder_height * 0.5  # half of cylinder height
    
        # Create base cylinder
        result = (
            cq.Workplane("XY")
            .circle(cylinder_diameter/2)
            .extrude(cylinder_height)
        )
    
        # Cut rectangular feature into the top
        result = (
            result.faces(">Z").workplane()
            .rect(rect_width, rect_height)
            .cutBlind(-rect_extrude_height)  # Negative for cutting downward
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00672355/gpt_generated.stl')
