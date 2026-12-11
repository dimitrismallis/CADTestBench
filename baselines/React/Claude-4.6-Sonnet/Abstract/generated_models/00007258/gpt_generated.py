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
        # Create a rectangular prism that is long (X), tall (Z), and narrow (Y)
        # Long: 100mm, Narrow: 15mm, Tall: 80mm
        length = 100  # long dimension along X
        width = 15    # narrow dimension along Y
        height = 80   # tall dimension along Z
    
        result = cq.Workplane("XY").box(length, width, height)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00007258/gpt_generated.stl')
