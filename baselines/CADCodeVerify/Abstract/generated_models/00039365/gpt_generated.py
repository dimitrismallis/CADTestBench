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
        base = 40      # base length of parallelogram
        height = 25    # height of parallelogram
        offset = 10    # horizontal offset for parallelogram top
        thickness = 12 # extrusion thickness
        square_size = 15  # side of the square hole
    
        # 1. Sketch a parallelogram as a wire
        parallelogram_pts = [
            (0, 0),
            (base, 0),
            (base + offset, height),
            (offset, height),
            (0, 0)
        ]
    
        # 2. Extrude the parallelogram
        solid = (
            cq.Workplane("XY")
            .polyline(parallelogram_pts)
            .close()
            .extrude(thickness)
        )
    
        # 3. Draw a square inside the parallelogram, centered
        # Find parallelogram center for square placement
        center_x = (base + offset) / 2
        center_y = height / 2
    
        # 4. Cut a square hole through the solid
        result = (
            solid
            .faces(">Z").workplane(centerOption="ProjectedOrigin")
            .center(center_x - base/2, center_y - height/2)  # Adjust for parallelogram's origin
            .rect(square_size, square_size)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00039365/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00039365/gpt_generated.step')
