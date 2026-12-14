import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Outer dimensions
        outer_size = 20
        # Inner dimensions (smaller than outer)
        inner_size = 15
        # Pipe length
        length = 50
    
        # Create outer square and extrude along Y-axis
        pipe = (
            cq.Workplane("XZ")
            .rect(outer_size, outer_size)
            .extrude(length)
        )
    
        # Create inner square and cut all the way through
        pipe = (
            pipe.faces("<Y")  # Select front face
            .workplane()
            .rect(inner_size, inner_size)
            .cutThruAll()  # Cut through entire length
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00037494/gpt_generated.stl')
