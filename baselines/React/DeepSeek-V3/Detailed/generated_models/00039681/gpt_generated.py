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
        # Outer diameter - slightly larger than largest hole
        outer_diameter = 0.85
    
        # Create base pipe with outer diameter
        pipe = (
            cq.Workplane("XY")
            .circle(outer_diameter/2)
            .extrude(0.56371)  # total height
        )
    
        # Cut first section (smaller hole)
        pipe = (
            pipe.faces("<Z").workplane()
            .circle(0.332143/2)
            .cutBlind(0.242143)  # first half height
        )
    
        # Cut second section (larger hole)
        pipe = (
            pipe.faces("<Z").workplane(offset=0.242143)  # start at end of first section
            .circle(0.728571/2)
            .cutBlind(0.321568)  # remaining height
        )
    
        # Add chamfer at transition point
        pipe = (
            pipe.faces(">Z[1]")  # select the face at the transition
            .edges()
            .chamfer(0.05)  # small chamfer for smooth transition
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00039681/gpt_generated.stl')
