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
        # Create outer cylinder
        cylinder = (
            cq.Workplane("XY")
            .circle(1.5/2)  # radius = diameter/2
            .extrude(0.381001)  # extrude to specified height
        )
    
        # Create through hole
        result = (
            cylinder
            .faces(">Z")  # select top face
            .workplane()  # create workplane on top face
            .circle(0.060198/2)  # radius of hole
            .cutThruAll()  # cut through entire cylinder
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520776/gpt_generated.stl')
