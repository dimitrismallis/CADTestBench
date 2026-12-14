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
        # Base hexagon
        base = (
            cq.Workplane("XY")
            .polygon(6, 30)  # Larger base diameter
            .extrude(10)     # Taller base
            .faces(">Z").fillet(2)  # Smooth top edge
        )
    
        # Second hexagon (smaller, rotated, less height)
        second = (
            base.faces(">Z").workplane()
            .transformed(rotate=(0, 0, 30))  # Rotate 30 degrees
            .polygon(6, 20)  # Noticeably smaller
            .extrude(7)      # Less height
            .faces(">Z").fillet(1.5)  # Smooth transition
        )
    
        # Third hexagon (even smaller, rotated differently)
        third = (
            second.faces(">Z").workplane()
            .transformed(rotate=(0, 0, -20))  # Rotate in opposite direction
            .polygon(6, 12)  # Significant size reduction
            .extrude(4)      # Much less height
            .faces(">Z").fillet(1)  # Smooth transition
        )
    
        # Triangular top (smallest, rotated differently)
        top = (
            third.faces(">Z").workplane()
            .transformed(rotate=(0, 0, 60))  # Different rotation angle
            .polygon(3, 6)   # Distinct triangle
            .extrude(2)      # Smallest height
            .faces(">Z").fillet(0.5)  # Final smoothing
        )
    
        return top
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00853706/gpt_generated.stl')
