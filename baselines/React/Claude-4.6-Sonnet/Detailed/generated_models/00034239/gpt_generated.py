import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        length = 1.5
        width = 1.2
        height = 0.15
    
        # Large central hole
        large_hole_dia = 0.675
    
        # Small holes
        small_hole_dia = 0.1968
        small_hole_radius = small_hole_dia / 2  # 0.0984
        edge_spacing = 0.033
    
        # X positions of small holes (from edges of rectangle)
        # Rectangle extends from -0.75 to +0.75 in X
        half_length = length / 2  # 0.75
        small_hole_x = half_length - edge_spacing - small_hole_radius
        # small_hole_x = 0.75 - 0.033 - 0.0984 = 0.6186
    
        # Build the model
        result = (
            cq.Workplane("XY")
            .box(length, width, height)
            # Large central hole
            .faces(">Z").workplane()
            .hole(large_hole_dia)
            # Small left hole
            .faces(">Z").workplane()
            .center(-small_hole_x, 0)
            .hole(small_hole_dia)
            # Small right hole
            .faces(">Z").workplane()
            .center(small_hole_x, 0)
            .hole(small_hole_dia)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00034239/gpt_generated.stl')
