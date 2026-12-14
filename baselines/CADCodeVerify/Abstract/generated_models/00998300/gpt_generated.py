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
        stem_width = 20
        stem_height = 80
        thickness = 8
        top_length = stem_height / 4  # 1/4 of stem height
        top_width = stem_width
        top_offset_from_top = 6  # distance from very top to top of horizontal bar
        skew_offset = 10  # how much the top bar is shifted to the right
    
        # Create the vertical stem
        stem = (
            cq.Workplane("XY")
            .rect(stem_width, stem_height)
            .extrude(thickness)
        )
    
        # Position for the horizontal bar:
        # Centered horizontally, but shifted right by skew_offset
        # Vertically, its top is 'top_offset_from_top' below the stem's top
        top_bar_center_y = (stem_height / 2) - top_offset_from_top - (top_length / 2)
        top_bar_center_x = skew_offset
    
        top_bar = (
            cq.Workplane("XY")
            .center(top_bar_center_x, top_bar_center_y)
            .rect(top_width, top_length)
            .extrude(thickness)
        )
    
        # Union the two parts
        result = stem.union(top_bar)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998300/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998300/gpt_generated.step')
