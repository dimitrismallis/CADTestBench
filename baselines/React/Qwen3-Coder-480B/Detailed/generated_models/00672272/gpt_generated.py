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
        # Main rectangle dimensions
        main_length = 0.647727
        main_width = 0.051136
        main_height = 0.025568
    
        # Small square dimensions
        small_length = main_length / 16  # ≈ 0.040483
        small_width = main_width         # 0.051136
        small_height = main_height / 3   # ≈ 0.008523
    
        # Create the main rectangular base
        base = cq.Workplane("XY").box(main_length, main_width, main_height)
    
        # Add the first small square feature on one short edge
        # Select the top face, then workplane, then create and extrude the feature
        result = (
            base
            .faces(">Z")  # Select top face of the base
            .workplane()
            .center(main_length/2 - small_length/2, 0)  # Position on one short edge, centered in width
            .rect(small_length, small_width)
            .extrude(small_height)
        )
    
        # Add the second small square feature on the opposite short edge
        result = (
            result
            .faces(">Z")  # Select top face again
            .workplane()
            .center(-main_length/2 + small_length/2, 0)  # Position on opposite short edge, centered in width
            .rect(small_length, small_width)
            .extrude(small_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00672272/gpt_generated.stl')
