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
        # Create a crescent shape using the fluent API
        # First create the 2D profile of the crescent
        large_circle = cq.Workplane("XY").circle(10)
        small_circle = cq.Workplane("XY").center(3, 0).circle(8)
    
        # Create the crescent by cutting the small circle from the large circle
        crescent_2d = large_circle.cut(small_circle)
    
        # Extrude the 2D crescent to create a 3D object
        result = crescent_2d.extrude(5)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00673733/gpt_generated.stl')
