import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a long rectangular prism (box)
        # Dimensions: 100mm long (X), 20mm wide (Y), 10mm tall (Z)
        box = cq.Workplane("XY").box(100, 20, 10)
        return box
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00003247/gpt_generated.stl')
