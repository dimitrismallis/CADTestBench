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
        rect_w = 0.75
        rect_h = 0.75
        semicircle_d = 0.75
        semicircle_r = semicircle_d / 2
        tag_height = 0.16071
        hole_d = semicircle_d / 4  # 0.1875
    
        # Build the U-shaped profile using Sketch API
        s = (
            cq.Sketch()
            # Rectangle, bottom edge at y=0, top at y=rect_h
            .rect(rect_w, rect_h, angle=0)
            .moved(cq.Location(cq.Vector(0, semicircle_r, 0)))
            # Semicircle at bottom, center at (0,0)
            .segment((-rect_w/2, 0), (rect_w/2, 0))
            .arc((rect_w/2, 0), (0, -semicircle_r), (-rect_w/2, 0))
            .assemble()
        )
    
        # Extrude the sketch
        tag = cq.Workplane("XY").placeSketch(s).extrude(tag_height)
    
        # Cut the hole at the center of the semicircle (0, -semicircle_r)
        tag = (
            tag
            .faces("<Z")
            .workplane(centerOption="ProjectedOrigin")
            .center(0, -semicircle_r)
            .hole(hole_d, tag_height)
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00031303/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00031303/gpt_generated.step')
