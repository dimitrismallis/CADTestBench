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
        rect_length = 60.0
        rect_width = 30.0
        rect_height = 10.0
        semicircle_radius = rect_width / 2  # 15mm, so it fits exactly on the width
    
        # 1. Create the rectangular block using Sketch API
        base_sketch = (
            cq.Sketch()
            .rect(rect_length, rect_width)
        )
        base = (
            cq.Workplane("XY")
            .placeSketch(base_sketch)
            .extrude(rect_height)
        )
    
        # 2. Sketch the semi-circle on the top face (flat edge along X axis)
        # The semi-circle will be centered on the top face, with its flat edge along the X axis
        semicircle_sketch = (
            cq.Sketch()
            .segment((-semicircle_radius, 0), (semicircle_radius, 0))  # flat edge
            .arc((semicircle_radius, 0), (0, semicircle_radius), (-semicircle_radius, 0))  # arc from right to left
            .assemble()
        )
    
        # 3. Place the semi-circle sketch on the top face, centered along X, at the top edge in Y
        # The top face center is at (0,0,rect_height), but we want the flat edge of the semi-circle to be flush with the top edge of the rectangle (Y = rect_width/2)
        cutout = (
            base
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, rect_width/2 - semicircle_radius)
            .placeSketch(semicircle_sketch)
            .cutBlind(-rect_height)  # cut down through the block
        )
    
        return cutout
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00995759/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00995759/gpt_generated.step')
