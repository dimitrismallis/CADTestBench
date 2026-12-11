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
        length = 0.475652
        bottom_width = 0.049547
        top_width = 0.198188
        height = 0.317101
    
        # Create the bottom rectangle
        result = cq.Workplane("XY").rect(length, bottom_width).extrude(height)
    
        # Add the top rectangle on top of the bottom one
        top_tier = cq.Workplane("XY", origin=(0, 0, height)).rect(length, top_width).extrude(height)
        result = result.add(top_tier)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00984833/gpt_generated.stl')
