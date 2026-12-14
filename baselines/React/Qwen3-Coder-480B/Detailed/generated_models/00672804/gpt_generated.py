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
        # Create a square base with length and width of 1.5 units
        # Extrude it to a height of 0.1125 units
        result = cq.Workplane("XY").rect(1.5, 1.5).extrude(0.1125)
    
        # Create a hole in the center with diameter of 0.15 units
        result = result.faces(">Z").workplane().hole(0.15)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00672804/gpt_generated.stl')
