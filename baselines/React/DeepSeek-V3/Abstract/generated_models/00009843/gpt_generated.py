import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Base rectangle dimensions
        base_width = 50
        base_length = 30
        base_height = 5
    
        # Middle rectangle dimensions (narrower on sides)
        middle_width_reduction = 5  # total reduction (2.5 each side)
        middle_length = base_length
        middle_height = 5
    
        # Trapezoid dimensions
        trapezoid_top_width = base_width - middle_width_reduction + 10  # 10mm wider than middle
        trapezoid_bottom_width = base_width - middle_width_reduction
        trapezoid_length = middle_length
        trapezoid_height = 10
        trapezoid_offset = 5  # offset amount for the "vertically opposite" effect
    
        # Create the model
        result = (
            cq.Workplane("XY")
            # Base rectangle
            .rect(base_width, base_length)
            .extrude(base_height)
    
            # Middle rectangle (narrower on sides)
            .faces(">Z").workplane()
            .rect(base_width - middle_width_reduction, middle_length)
            .extrude(middle_height)
    
            # Trapezoid on top - offset to create "vertically opposite" effect
            .faces(">Z").workplane()
            .rect(trapezoid_bottom_width, trapezoid_length)  # bottom of trapezoid
            .workplane(offset=trapezoid_height, centerOption="CenterOfMass")
            .transformed(offset=(trapezoid_offset, 0, 0))  # offset the top rectangle
            .rect(trapezoid_top_width, trapezoid_length)   # top of trapezoid
            .loft()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00009843/gpt_generated.stl')
