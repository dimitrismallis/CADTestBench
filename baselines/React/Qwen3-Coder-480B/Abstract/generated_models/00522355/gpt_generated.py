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
        # Parameters
        outer_radius = 50
        inner_radius = 40
        height = 100
        tiny_hole_radius = 5
    
        # Create outer cylinder (solid)
        outer_cylinder = cq.Workplane("XY").circle(outer_radius).extrude(height)
    
        # Create inner cylinder to make it hollow
        inner_cylinder = cq.Workplane("XY").circle(inner_radius).extrude(height)
    
        # Subtract inner cylinder from outer to create hollow cylinder with closed bottom
        hollow_cylinder = outer_cylinder.cut(inner_cylinder)
    
        # Create a tiny hole in the center of the bottom
        result = hollow_cylinder.faces("<Z").workplane().circle(tiny_hole_radius).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00522355/gpt_generated.stl')
