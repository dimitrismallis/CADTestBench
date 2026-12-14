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
        cylinder_diameter = 0.988192
        cylinder_height = 0.75
        octagon_diameter = 0.79436
    
        # Create the cylinder using fluent API
        cylinder = cq.Workplane("XY").circle(cylinder_diameter/2).extrude(cylinder_height)
    
        # Create an octagonal hole using fluent API
        # The polygon method takes (nSides, diameter) for a regular polygon
        result = (
            cylinder
            .faces(">Z")
            .workplane()
            .polygon(8, octagon_diameter)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997536/gpt_generated.stl')
