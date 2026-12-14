import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a square plate (20x20x2mm)
        result = cq.Workplane("XY").rect(20, 20).extrude(2)
    
        # Cut a smaller rectangular hole (5x3mm) through the center
        result = result.faces(">Z").workplane().rect(5, 3).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00037161/gpt_generated.stl')
