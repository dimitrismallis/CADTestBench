import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        large_diameter = 100  # mm - very large diameter
        short_height = 20     # mm - short height
        cutout_diameter = 10  # mm - small circular cutout at center
    
        # Create the short, wide cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(short_height, large_diameter / 2)
            .faces(">Z")
            .workplane()
            .hole(cutout_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00009044/gpt_generated.stl')
