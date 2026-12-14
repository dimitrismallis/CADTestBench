import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:

        length:float = 6.25
        width:float =75 
        height:float = 0.34

        rectangle:cq.Workplane = cq.Workplane("XY").box(length, width, height)

        part:cq.Workplane = (
            cq.Workplane("XY")
            .union(rectangle.translate((-length/2+height/2,0,0)))
            .union(rectangle.translate((-length/2+height/2,0,0)).rotate((0,1,0),(0,0,0),90))
        )

        part = part.translate((-height/2, -width/2, -height/2)).rotate((0, 0, 1),(0, 0, 0), -90)
        return part

    final_result = create_cad()
    return final_result


final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00002221/gpt_generated.stl')
