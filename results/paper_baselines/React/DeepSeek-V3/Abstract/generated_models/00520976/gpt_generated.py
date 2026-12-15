import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Main square dimensions
        main_size = 50
        height = 20
        small_size = main_size / 4  # Now 1/4th size
        cut_depth = height / 2  # Cut only halfway through
    
        # Create main box
        result = cq.Workplane("XY").box(main_size, main_size, height)
    
        # Calculate offset for smaller square (align top-right corners)
        offset_x = (main_size/2) - (small_size/2)
        offset_y = (main_size/2) - (small_size/2)
    
        # Create cutout at top-right corner with fillet
        result = (result
            .faces(">Z")  # Select top face
            .workplane()  # Create workplane on top face
            .transformed(offset=(offset_x, offset_y, 0))  # Move to top-right corner
            .rect(small_size, small_size)  # Create smaller square
            .cutBlind(-cut_depth)  # Cut downward halfway
            .faces("<Z[-1]")  # Select bottom face of cutout
            .edges()  # Select all edges of cutout
            .fillet(2)  # Add fillet to edges
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520976/gpt_generated.stl')
