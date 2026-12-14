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
        # Define parameters
        large_radius = 0.489821
        small_radius = 0.319623
        offset = 0.260308
        height = 0.006808
    
        # Create the base shape with two overlapping large circles
        result = (
            cq.Workplane("XY")
            .moveTo(-offset/2, 0)
            .circle(large_radius)
            .moveTo(offset/2, 0)
            .circle(large_radius)
            .extrude(height)
        )
    
        # Create cutouts with small circles
        cutouts = (
            cq.Workplane("XY")
            .moveTo(-offset/2, 0)
            .circle(small_radius)
            .moveTo(offset/2, 0)
            .circle(small_radius)
            .extrude(height)
        )
    
        # Subtract the cutouts from the main shape
        result = result.cut(cutouts)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00996457/gpt_generated.stl')
