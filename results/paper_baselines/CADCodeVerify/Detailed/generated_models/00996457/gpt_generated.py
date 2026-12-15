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
        r_large = 0.489821
        r_small = 0.319623
        offset = 0.260308
        h = 0.006808
    
        # Centers of the circles
        c1 = (-offset/2, 0)
        c2 = (offset/2, 0)
    
        # Create sketch with two large circles (additive)
        s = (
            cq.Sketch()
            .circle(r_large).moved(cq.Location(cq.Vector(*c1)))
            .circle(r_large).moved(cq.Location(cq.Vector(*c2)))
            # Subtract two smaller circles at same centers
            .circle(r_small, mode="s").moved(cq.Location(cq.Vector(*c1)))
            .circle(r_small, mode="s").moved(cq.Location(cq.Vector(*c2)))
        )
    
        # Extrude the sketch to the specified height
        result = cq.Workplane("XY").placeSketch(s).extrude(h)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996457/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996457/gpt_generated.step')
