import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create first cylinder (largest diameter)
        part = cq.Workplane("XY").cylinder(20, 10)  # height=20, radius=10
    
        # Add second cylinder (same height, smaller diameter) centered on first cylinder's base
        part = part.faces("<Z").workplane().cylinder(20, 5)  # height=20, radius=5
    
        # Add third cylinder (shorter height, larger diameter) centered on second cylinder's top
        part = part.faces(">Z").workplane().cylinder(10, 15)  # height=10, radius=15
    
        # Create a single through-hole that runs through all three cylinders
        part = part.faces(">Z").workplane(-30).hole(4)  # diameter=4, offset to go through all
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00003763/gpt_generated.stl')
