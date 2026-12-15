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
        height = 0.01463
        outer_diameter = 1.5
        inner_diameter = 1.45232
    
        # Calculate radii
        outer_radius = outer_diameter / 2
        inner_radius = inner_diameter / 2
    
        # Create the ring by making outer cylinder and cutting inner cylinder
        ring = (cq.Workplane("XY")
                .circle(outer_radius)
                .extrude(height)
                .faces(">Z")
                .workplane()
                .circle(inner_radius)
                .cutBlind(-height))
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00005358/gpt_generated.stl')
