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
        # Create the bulb (small cylinder) with fillet on top and bottom edges
        thermometer = (
            cq.Workplane("XY")
            .circle(0.15/2)  # diameter to radius conversion
            .extrude(0.0375)  # height of bulb
            .edges(">Z or <Z")  # select top and bottom circular edges
            .fillet(0.01)  # add small fillet for rounded edge
        )
    
        # Add the stem (long rectangle) extending from bulb edge
        thermometer = (
            thermometer
            .faces(">Z")  # select top face of bulb
            .workplane(centerOption="CenterOfMass")
            .transformed(offset=(0, 0.15/2 + 0.093715/2, 0))  # position at edge + half stem width
            .rect(0.691425, 0.093715)  # create rectangle profile
            .extrude(0.02625)  # slightly less than bulb height
        )
    
        # Rotate entire assembly to vertical orientation with stem pointing up (270° around X-axis)
        thermometer = thermometer.rotate((0,0,0), (1,0,0), 270)
    
        return thermometer
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520699/gpt_generated.stl')
