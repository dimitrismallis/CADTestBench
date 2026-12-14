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
        main_width = 50.0
        main_length = 50.0
        main_height = 20.0
    
        small_width = main_width / 5  # 1/5th of main width
        small_length = main_length
        small_height = main_height
    
        # Create the main square and extrude in +Z direction
        main_body = cq.Workplane("XY").box(main_width, main_length, main_height, centered=(True, True, False))
    
        # Create left groove - positioned at the left edge of the main body
        left_groove = (
            cq.Workplane("XY")
            .center(-main_width/2 - small_width/2, 0)  # Position to the left of main body
            .rect(small_width, small_length)
            .extrude(-small_height)  # Extrude in -Z direction
        )
    
        # Create right groove - positioned at the right edge of the main body
        right_groove = (
            cq.Workplane("XY")
            .center(main_width/2 + small_width/2, 0)  # Position to the right of main body
            .rect(small_width, small_length)
            .extrude(-small_height)  # Extrude in -Z direction
        )
    
        # Combine all parts
        result = main_body.union(left_groove).union(right_groove)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520130/gpt_generated.stl')
