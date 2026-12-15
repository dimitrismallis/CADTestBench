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
        # Create base cylinder
        base_diameter = 0.567213
        base_height = 0.5625
    
        # Create top cylinder
        top_diameter = 0.266022
        top_height = 0.1875
    
        # Start with base cylinder
        result = cq.Workplane("XY").circle(base_diameter/2).extrude(base_height)
    
        # Add top cylinder on the top face of base cylinder
        result = result.faces(">Z").workplane().circle(top_diameter/2).extrude(top_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00995843/gpt_generated.stl')
