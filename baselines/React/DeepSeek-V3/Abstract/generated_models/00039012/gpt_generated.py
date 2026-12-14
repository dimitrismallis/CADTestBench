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
        pipe_length = 50  # mm
        outer_diameter = 20  # mm
        inner_diameter = 15  # mm
        flange_thickness = 2  # mm
        flange_extension = 5  # mm (how much flange extends beyond pipe)
    
        # Create pipe with flange
        pipe = (
            cq.Workplane("XY")
            # Create outer profile (pipe + flange)
            .circle(outer_diameter/2 + flange_extension)
            .extrude(flange_thickness)  # thin flange part
            .faces(">Z")
            .workplane()
            .circle(outer_diameter/2)
            .extrude(pipe_length - flange_thickness)  # main pipe part
            # Cut inner hollow
            .faces(">Z")
            .workplane()
            .circle(inner_diameter/2)
            .cutThruAll()
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00039012/gpt_generated.stl')
