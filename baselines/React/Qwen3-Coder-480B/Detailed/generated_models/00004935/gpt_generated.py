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
        # Define parameters
        base_diameter = 1.5
        base_height = 0.114796
    
        top_diameter = 1.17857
        top_height = 0.306123
    
        # Create base cylinder
        base_cylinder = cq.Workplane("XY").circle(base_diameter/2).extrude(base_height)
    
        # Create top cylinder and position it on top of the base
        top_cylinder = cq.Workplane("XY").circle(top_diameter/2).extrude(top_height).translate((0, 0, base_height))
    
        # Combine both cylinders
        result = base_cylinder.union(top_cylinder)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00004935/gpt_generated.stl')
