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
        # Define parameters
        base_width = 20
        top_width = 10
        height = 8
        angle = 70
        thickness = 3
        fillet_radius = 1
        chamfer_size = 0.5
    
        # Calculate trapezoid parameters (Sketch.trapezoid uses width, height, angle)
        # Width is the average of top and bottom for the sketch method
        sketch_width = (base_width + top_width) / 2
    
        # Create trapezoid sketch
        trapezoid_sketch = cq.Sketch().trapezoid(sketch_width, height, angle)
    
        # Create plate with fillets and chamfers
        plate = (
            cq.Workplane("XY")
            .placeSketch(trapezoid_sketch)
            .extrude(thickness)
            .edges("|Z").fillet(fillet_radius)  # Fillet vertical edges
            .faces(">Z").edges().chamfer(chamfer_size)  # Chamfer top edges
        )
    
        return plate
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00999141/gpt_generated.stl')
