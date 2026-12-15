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
        rect_w = 40
        rect_h = 25
        cutout = 6  # size of square cutouts
    
        # Create the main rectangle sketch
        s = (
            cq.Sketch()
            .rect(rect_w, rect_h)
            # Place small squares at each corner, subtract mode ("s")
            .push([(rect_w/2 - cutout/2, rect_h/2 - cutout/2),
                   (-(rect_w/2 - cutout/2), rect_h/2 - cutout/2),
                   (rect_w/2 - cutout/2, -(rect_h/2 - cutout/2)),
                   (-(rect_w/2 - cutout/2), -(rect_h/2 - cutout/2))])
            .rect(cutout, cutout, mode="s")
        )
    
        # Extrude the sketch to make a 3D object
        result = cq.Workplane("XY").placeSketch(s).extrude(5)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670274/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670274/gpt_generated.step')
