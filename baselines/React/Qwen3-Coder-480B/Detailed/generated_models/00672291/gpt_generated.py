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
        main_length = 0.75      # Length of main body
        main_width = 0.015      # Width of main body
        main_height = 0.3       # Height of main body
        extension_width = 0.15  # Width of extension
        extension_height = main_width  # Height of extension (equal to main body width)
        extension_length = main_height  # Length of extension (same as main body height)
    
        # Create main body
        main_body = cq.Workplane("XY").box(main_length, main_width, main_height, centered=False)
    
        # Create extension and position it to form L shape
        # The extension will be attached to the main body at one end
        extension = (
            cq.Workplane("XY")
            .box(extension_width, extension_height, extension_length, centered=False)
            .translate((0, main_width, 0))
        )
    
        # Union the two parts
        result = main_body.union(extension)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00672291/gpt_generated.stl')
