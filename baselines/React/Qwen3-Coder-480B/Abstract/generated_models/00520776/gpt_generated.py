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
        # Create outer cylinder
        outer_radius = 10
        height = 20
    
        # Small hole radius
        hole_radius = 0.5
    
        # Create the outer cylinder by extruding a circle
        result = cq.Workplane("XY").circle(outer_radius).extrude(height)
    
        # Create a small hole by selecting the top face, creating a workplane,
        # drawing a small circle and cutting through all
        result = result.faces(">Z").workplane().circle(hole_radius).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00520776/gpt_generated.stl')
