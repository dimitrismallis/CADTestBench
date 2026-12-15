import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a short cylinder with large diameter
        # Height = 5mm (short), Diameter = 100mm (large)
        cylinder = cq.Workplane("XY").cylinder(height=5, radius=50)
        return cylinder
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670106/gpt_generated.stl')
