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
        # Create the main cylinder with more noticeable hole
        result = (
            cq.Workplane("XY")
            .circle(10)  # Radius of 10mm (20mm diameter)
            .extrude(30)  # Extrude 30mm tall
            .faces(">Z")
            .workplane()
            .circle(0.5)  # Radius of 0.5mm (1mm diameter hole)
            .cutThruAll()  # Cut through entire cylinder
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520776/gpt_generated.stl')
