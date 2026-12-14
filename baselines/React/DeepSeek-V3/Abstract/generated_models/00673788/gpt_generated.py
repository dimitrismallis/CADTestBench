import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a large square base (100x100mm) and extrude it slightly (10mm)
        result = cq.Workplane("XY").box(100, 100, 10)
    
        # Create a right triangle cutout in the bottom-right corner
        # Triangle will have equal legs of 60mm each
        result = (
            result.faces("<Z")  # Select bottom face
            .workplane()  # Create workplane on bottom face
            .moveTo(50, -50)  # Move to bottom-right corner (half of 100mm square)
            .lineTo(-10, -50)  # Left 60mm (50 - (-10) = 60)
            .lineTo(50, 10)  # Up 60mm (10 - (-50) = 60)
            .close()  # Complete the triangle
            .cutThruAll()  # Cut through entire thickness
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00673788/gpt_generated.stl')
