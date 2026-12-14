import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define parameters
        base_diameter = 20
        height = 10
        hole_diameter = 5
        hole_pattern_size = 15
    
        # Create base cylinder
        result = (cq.Workplane("XY")
                  .circle(base_diameter/2)
                  .extrude(height))
    
        # Add chamfer to top edge
        result = result.faces(">Z").edges().chamfer(0.5)
    
        # Add four through holes in square pattern
        result = (result.faces(">Z").workplane()
                  .rect(hole_pattern_size, hole_pattern_size, forConstruction=True)
                  .vertices()
                  .hole(hole_diameter, depth=height))  # Holes go through entire height
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00034243/gpt_generated.stl')
