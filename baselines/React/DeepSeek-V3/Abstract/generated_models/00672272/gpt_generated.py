import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Main dimensions
        main_length = 100  # Length of the main rectangle
        main_width = 20    # Width of the main rectangle
        main_height = 6    # Height of the main rectangle
    
        # Create main rectangular base
        result = (
            cq.Workplane("XY")
            .rect(main_length, main_width)
            .extrude(main_height)
        )
    
        # Small square dimensions
        square_size = main_length / 16  # 1/16th of main length as requested
        small_height = main_height / 3
    
        # First small square on one width side
        result = (
            result
            .faces(">Y")  # Select the face at the positive Y end
            .workplane(centerOption="CenterOfMass")
            .rect(square_size, square_size)
            .extrude(small_height)
        )
    
        # Second small square on the other width side
        result = (
            result
            .faces("<Y")  # Select the face at the negative Y end
            .workplane(centerOption="CenterOfMass")
            .rect(square_size, square_size)
            .extrude(small_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00672272/gpt_generated.stl')
