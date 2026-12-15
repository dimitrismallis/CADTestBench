import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        large_square_size = 20.0   # side length of the larger (bottom) square
        small_square_size = 16.0   # side length of the smaller (top) square
        extrude_height = 2.0       # extrusion height for each square
    
        # Create the bottom (larger) square extruded
        result = (
            cq.Workplane("XY")
            .rect(large_square_size, large_square_size)
            .extrude(extrude_height)
        )
    
        # Create the top (smaller) square extruded on top of the first
        result = (
            result
            .faces(">Z")
            .workplane()
            .rect(small_square_size, small_square_size)
            .extrude(extrude_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00676218/gpt_generated.stl')
