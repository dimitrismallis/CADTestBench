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
        square_size = 40
        thickness = 5
        large_circle_d = 24
        small_circle_d = 8
        small_circle_offset = 12  # distance from center to left/right for small circles
    
        # Create the square base
        result = (
            cq.Workplane("XY")
            .rect(square_size, square_size)
            .extrude(thickness)
        )
    
        # Cut the large center circle
        result = (
            result
            .faces(">Z").workplane()
            .center(0, 0)
            .circle(large_circle_d / 2)
            .cutThruAll()
        )
    
        # Cut the two small side circles
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(-small_circle_offset, 0), (small_circle_offset, 0)])
            .circle(small_circle_d / 2)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00034239/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00034239/gpt_generated.step')
