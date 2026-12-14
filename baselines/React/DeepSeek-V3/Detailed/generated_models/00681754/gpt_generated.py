import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the rectangular block
        result = (
            cq.Workplane("XY")
            .box(1.09115, 1.5, 0.361568)
            # Add cylinder on top
            .faces(">Z")
            .workplane()
            .circle(0.427203/2)  # radius = diameter/2
            .extrude(0.271176)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00681754/gpt_generated.stl')
