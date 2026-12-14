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
        # Create a trapezium sketch using Sketch API methods
        trapezoid_sketch = (
            cq.Sketch()
            .segment((-10, 0), (10, 0), "bottom")  # Bottom side (20mm)
            .segment((10, 0), (5, 10), "right")    # Right side (angled)
            .segment((5, 10), (-5, 10), "top")     # Top side (10mm)
            .segment((-5, 10), (-10, 0), "left")   # Left side (angled)
            .assemble()  # Combine segments into a closed wire
        )
    
        # Create the prism by extruding the sketch
        prism = cq.Workplane("XY").placeSketch(trapezoid_sketch).extrude(15)  # Extrude 15mm
    
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00985494/gpt_generated.stl')
