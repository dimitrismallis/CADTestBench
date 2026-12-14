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
        square_size = 40.0          # square side length on XZ plane
        base_thickness = 6.0        # small extrusion distance along Y
        pillar_width = square_size / 2.0  # half-width rectangle
        pillar_height = 180.0       # large extrusion distance along Y
    
        # Base: square on XZ, extrude along +Y
        result = (
            cq.Workplane("XZ")
            .rect(square_size, square_size)
            .extrude(base_thickness)  # extrudes normal to XZ => along +Y
            # Pillar: smaller rectangle on top face, extrude tall along +Y
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .rect(square_size, pillar_width)  # same length as square, half width
            .extrude(pillar_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00522404/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00522404/gpt_generated.step')
