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
        height = 0.26068
        outer_diameter = 1.5
        reduction_per_side = 0.013033
    
        # Calculate radii
        outer_radius = outer_diameter / 2
        inner_diameter = outer_diameter - 2 * reduction_per_side
        inner_radius = inner_diameter / 2
    
        # Create the ring by making a cylinder and cutting out the center
        ring = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(height)
            .faces(">Z")
            .workplane()
            .circle(inner_radius)
            .cutThruAll()
        )
    
        return ring
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670279/gpt_generated.stl')
