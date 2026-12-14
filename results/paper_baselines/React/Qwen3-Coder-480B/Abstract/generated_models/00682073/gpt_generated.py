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
        # Define base dimensions
        base_length = 60
        base_width = 40
        base_height = 20
    
        # Calculate cutout dimensions (2/3 of base dimensions)
        cutout_length = base_length * 2/3
        cutout_width = base_width * 2/3
    
        # Create base rectangular block
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Create cutout - position on top face, centered
        result = (base
                  .faces(">Z")  # Select top face
                  .workplane()  # Create workplane on top face
                  .rect(cutout_length, cutout_width)  # Draw cutout rectangle
                  .cutThruAll())  # Cut through entire block to create U-shape
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00682073/gpt_generated.stl')
