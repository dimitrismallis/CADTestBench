import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_diameter = 100  # mm - large diameter
        height = 40           # mm - height less than diameter
        hole_diameter = 15    # mm - small central cutout
    
        # Create the large cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(height, outer_diameter / 2)
            .faces(">Z")
            .workplane()
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00001490/gpt_generated.stl')
