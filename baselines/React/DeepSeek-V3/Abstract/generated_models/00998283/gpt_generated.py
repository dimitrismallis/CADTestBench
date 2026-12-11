import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a long 3D trapezoidal prism
    
        # Define trapezoid dimensions
        bottom_width = 30.0  # mm - longer base
        top_width = 10.0     # mm - shorter base
        height = 8.0         # mm - height of 2D trapezoid
        extrusion_length = 100.0  # mm - length of 3D prism
    
        # Create isosceles trapezoid sketch using Sketch API
        trapezoid = (
            cq.Sketch()
            .trapezoid(bottom_width, top_width, height)  # width1, width2, height
            .reset()  # Clear any selections
        )
    
        # Extrude the trapezoid to create the prism
        result = (
            cq.Workplane("XY")  # Start on XY plane
            .placeSketch(trapezoid)  # Place the trapezoid sketch
            .extrude(extrusion_length)  # Extrude to create 3D shape
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998283/gpt_generated.stl')
