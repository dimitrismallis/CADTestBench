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
        # Create base triangle
        triangle = (
            cq.Workplane("XY")
            .polygon(3, 30)  # Equilateral triangle
        )
    
        # Add holes at vertices (as separate circles)
        with_holes = (
            triangle
            .vertices()
            .circle(1)  # 1mm radius holes
        )
    
        # Extrude the combined profile (triangle minus holes)
        extruded = with_holes.extrude(5)  # 5mm thickness
    
        # Cut the top to create a flat surface
        extruded = (
            extruded
            .faces(">Z").workplane(offset=-4)  # Just below top surface
            .moveTo(0, 0)
            .rect(40, 40)  # Large enough to cover the triangle
            .cutBlind(5)  # Cut down through the top
        )
    
        # Fillet the bottom edges more carefully
        final_result = (
            extruded
            .faces("<Z")  # Select only bottom face
            .edges()  # Select all edges on bottom face
            .fillet(2)  # Apply fillet
        )
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, '/home/make/GIT_CODE/cad-experiments-runner/experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998356/gpt_generated.stl')
