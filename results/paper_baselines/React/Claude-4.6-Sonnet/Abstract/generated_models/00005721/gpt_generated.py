import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define vertices of an obtuse scalene triangle
        # A = (0, 0), B = (10, 0), C = (2, 2)
        # Angle at C ≈ 121° (obtuse), all sides different (scalene)
        # AB = 10, BC ≈ 8.25, AC ≈ 2.83
    
        A = (0, 0)
        B = (10, 0)
        C = (2, 2)
    
        thickness = 1.0  # extrusion thickness in mm
    
        # Create the triangle using the Workplane lineTo approach
        result = (
            cq.Workplane("XY")
            .moveTo(A[0], A[1])
            .lineTo(B[0], B[1])
            .lineTo(C[0], C[1])
            .close()
            .extrude(thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00005721/gpt_generated.stl')
