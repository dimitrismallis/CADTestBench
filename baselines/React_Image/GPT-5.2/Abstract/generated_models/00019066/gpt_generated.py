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
        # Parameters (mm)
        width = 20.0
        length = 1.5 * width          # 30 mm
        base_thickness = 2.0          # marginal extrusion
    
        rod_side = 3.0                # very small rod cross-section
        rod_height = 3.0 * length     # 90 mm (3x rectangle length)
    
        # Base plate
        base = cq.Workplane("XY").box(length, width, base_thickness, centered=True)
    
        # Add rod on the top face, located at one corner of the rectangle
        # Corner of top face in XY coordinates: (±length/2, ±width/2)
        rod = (
            base.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(length / 2 - rod_side / 2, width / 2 - rod_side / 2)
            .rect(rod_side, rod_side)
            .extrude(rod_height, combine=True)
        )
    
        return rod
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00019066/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00019066/gpt_generated.step')
