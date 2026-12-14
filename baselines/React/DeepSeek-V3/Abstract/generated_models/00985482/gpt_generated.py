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
        # Create the main trapezoid shape with fillets
        outer_trap = (
            cq.Sketch()
            .trapezoid(50, 40, 60)  # width=50, height=40, angle=60 degrees
            .vertices()
            .fillet(3)  # Fillet the corners
        )
    
        # Create the inner trapezoid (hole) shape with fillets
        inner_trap = (
            cq.Sketch()
            .trapezoid(35, 25, 60)  # Smaller dimensions
            .vertices()
            .fillet(2)  # Fillet the hole corners
        )
    
        # Create the 3D model
        result = (
            cq.Workplane("XY")
            .placeSketch(outer_trap)
            .extrude(15)  # Extrude main trapezoid
            .faces(">Z")
            .edges()  # Select top edges
            .fillet(1)  # Fillet top edges before cutting hole
            .faces(">Z")
            .workplane()
            .placeSketch(inner_trap)
            .cutBlind(10)  # Cut hole 10mm deep
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00985482/gpt_generated.stl')
