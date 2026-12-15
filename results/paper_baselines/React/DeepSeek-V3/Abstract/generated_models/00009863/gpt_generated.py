import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a short (height), wide (depth), long (length) rectangular prism
        # Dimensions: length=100mm (long), width=60mm (wide), height=20mm (short)
        box = cq.Workplane("XY").box(100, 60, 20)
        return box
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00009863/gpt_generated.stl')
