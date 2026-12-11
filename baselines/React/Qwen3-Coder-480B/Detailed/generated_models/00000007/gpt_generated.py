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
        # Create a workplane on the XY plane
        # Draw a circle with radius 0.75 units
        # Extrude the circle by 0.20923 units
        result = cq.Workplane("XY").circle(0.75).extrude(0.20923)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00000007/gpt_generated.stl')
