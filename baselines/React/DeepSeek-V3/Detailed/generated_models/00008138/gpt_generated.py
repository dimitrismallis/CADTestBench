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
        height = 0.75
        outer_diameter = 0.07812
        inner_diameter = 0.046741
        outer_radius = outer_diameter / 2
        inner_radius = inner_diameter / 2
    
        # Create hollow cylinder
        cylinder = (
            cq.Workplane("XY")
            .cylinder(height, outer_radius)
            .faces(">Z")
            .workplane()
            .hole(inner_diameter)
            .translate((0, 0, height/2))  # Center vertically
        )
    
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00008138/gpt_generated.stl')
