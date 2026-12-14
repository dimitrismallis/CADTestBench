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
        outer_diameter = 30
        inner_diameter = 20
        length = 100
    
        # Create main hollow cylinder
        cylinder = (
            cq.Workplane("XY")
            .circle(outer_diameter/2)
            .extrude(length)
            .faces(">Z")
            .workplane()
            .circle(inner_diameter/2)
            .cutThruAll()
        )
    
        # Create precise semi-circular cutting tool
        cutting_tool = (
            cq.Workplane("YZ")  # Align to YZ plane for side cut
            .workplane(offset=0)  # Center along X axis
            .moveTo(0, outer_diameter/2)
            .radiusArc((0, -outer_diameter/2), outer_diameter/2)
            .close()
            .extrude(outer_diameter, both=False)  # Cut only in positive X direction
            .translate((0, 0, length/2))  # Position at middle of cylinder
        )
    
        # Perform the cut
        final_result = cylinder.cut(cutting_tool)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520402/gpt_generated.stl')
