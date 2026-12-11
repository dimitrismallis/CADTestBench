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
        outer_diameter = 20  # mm
        wall_thickness = 2   # mm
        height = 20          # mm
    
        # Calculate inner diameter
        inner_diameter = outer_diameter - 2 * wall_thickness
    
        # Create hollow cylinder in one fluent chain
        result = (
            cq.Workplane("XY")
            .circle(outer_diameter/2)
            .extrude(height)
            .faces(">Z")
            .workplane()
            .circle(inner_diameter/2)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00004495/gpt_generated.stl')
