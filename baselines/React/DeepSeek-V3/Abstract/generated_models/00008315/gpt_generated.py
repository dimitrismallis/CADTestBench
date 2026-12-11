import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create an even more exaggerated tall, very long, and very narrow rectangular prism
        # New dimensions: length (X) = 500mm, width (Y) = 5mm, height (Z) = 100mm
        prism = cq.Workplane("XY").box(500, 5, 100)
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00008315/gpt_generated.stl')
