import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters for the first (larger) rectangle
        base_length = 100.0
        base_width = 60.0
        base_height = 20.0
    
        # Parameters for the second (smaller) rectangle
        top_length = 70.0
        top_width = 40.0
        top_height = 15.0
    
        # Step 1: Draw and extrude the base rectangle
        result = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
        )
    
        # Step 2: Select the top face of the base, create a workplane,
        # draw a smaller rectangle centered at the same point, and extrude upward
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(top_length, top_width)
            .extrude(top_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997852/gpt_generated.stl')
