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
        large_r = 0.489821
        small_r = 0.319623
        offset = 0.260308
        height = 0.006808
    
        cx1 = -offset / 2  # -0.130154
        cx2 = offset / 2   # 0.130154
    
        # Create the sketch using the Sketch API
        # First, create the union of two large circles, then subtract two small circles
        s = (
            cq.Sketch()
            .circle(large_r, mode="a")           # large circle at origin (will move)
            .push([(cx1, 0)])
            .circle(large_r, mode="a")
            .reset()
            .push([(cx2, 0)])
            .circle(large_r, mode="a")
            .reset()
            .push([(cx1, 0)])
            .circle(small_r, mode="s")
            .reset()
            .push([(cx2, 0)])
            .circle(small_r, mode="s")
            .reset()
        )
    
        result = cq.Workplane("XY").placeSketch(s).extrude(height)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00996457/gpt_generated.stl')
