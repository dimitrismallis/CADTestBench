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
        # Parameters for the hollow cylinder
        outer_radius = 10
        inner_radius = 2
        height = 100
    
        # Create a hollow cylinder by extruding an annular ring
        # Start with the outer circle
        outer_circle = cq.Workplane("XY").circle(outer_radius)
    
        # Extrude to create the outer cylinder
        outer_cylinder = outer_circle.extrude(height)
    
        # Cut out the inner cylinder to make it hollow
        hollow_cylinder = outer_cylinder.faces(">Z").workplane().circle(inner_radius).cutThruAll()
    
        # Center the cylinder on the origin (it's already centered by default with extrude)
        return hollow_cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00004596/gpt_generated.stl')
