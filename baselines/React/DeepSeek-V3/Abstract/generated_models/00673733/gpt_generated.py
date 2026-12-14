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
        # Create a balanced crescent shape
        crescent = (
            cq.Sketch()
            .circle(12)  # Larger outer circle
            .circle(8, mode='s')  # Subtract smaller circle
            .moved(cq.Vector(4, 0, 0))  # Adjusted offset
        )
    
        # Extrude with fillets for smooth edges
        result = (
            cq.Workplane("XY")
            .placeSketch(crescent)
            .extrude(3)  # Thicker extrusion
            .edges("not(|Z)")  # Select all non-vertical edges (top and bottom)
            .fillet(0.5)  # Add fillet to smooth edges
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00673733/gpt_generated.stl')
