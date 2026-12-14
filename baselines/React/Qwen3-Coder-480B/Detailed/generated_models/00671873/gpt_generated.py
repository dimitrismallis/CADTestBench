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
        # Define dimensions
        base_length = 0.75
        base_width = 0.658737
        base_height = 0.284211
    
        top_length = 0.347368
        top_height = 0.135789
    
        # Create the side profile using Sketch API with two rectangles
        profile = (
            cq.Sketch()
            # Draw the base rectangle
            .rect(base_length, base_height, mode='a')
            # Draw the top rectangle positioned on top and centered
            .push([(0, base_height + top_height/2)])
            .rect(top_length, top_height, mode='a')
        )
    
        # Extrude the profile to create the 3D model
        result = cq.Workplane("XY").placeSketch(profile).extrude(base_width / 2, both=True)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00671873/gpt_generated.stl')
