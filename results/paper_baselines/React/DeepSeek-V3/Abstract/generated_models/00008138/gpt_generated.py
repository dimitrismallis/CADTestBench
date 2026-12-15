import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a hollow cylinder (tube) by extruding a ring profile
        # Parameters:
        inner_radius = 10  # medium sized inner radius
        outer_radius = 12  # 2mm wall thickness
        length = 100       # very long length
    
        # Create the hollow cylinder by extruding a ring profile
        tube = (
            cq.Workplane("XY")
            .circle(outer_radius)  # outer circle
            .circle(inner_radius)  # inner circle (will be subtracted)
            .extrude(length)
        )
    
        return tube
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00008138/gpt_generated.stl')
