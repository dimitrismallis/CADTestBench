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
        # Create a cylinder with axis along X-axis
        # diameter = 1.5, so radius = 0.75
        # height = 0.440903
        # Use direct=(1,0,0) to align axis with X-axis
        result = cq.Workplane("YZ").cylinder(height=0.440903, radius=0.75)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00670106/gpt_generated.stl')
