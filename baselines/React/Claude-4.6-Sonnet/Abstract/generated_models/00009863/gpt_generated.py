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
        # Create a rectangular prism that is:
        # - Long: 150mm in X direction
        # - Wide: 80mm in Y direction
        # - Short: 20mm in Z direction (height)
        result = cq.Workplane("XY").box(150, 80, 20)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00009863/gpt_generated.stl')
