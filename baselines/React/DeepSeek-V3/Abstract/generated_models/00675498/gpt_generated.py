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
        # Create base rectangle (30x15mm)
        result = cq.Workplane("XY").rect(30, 15)
    
        # Create first trapezoid centered on top of rectangle
        # Base matches rectangle width (30mm), top is 20mm, height 10mm
        result = (
            result
            .moveTo(-15, 7.5)  # Move to top-right corner of rectangle
            .hLine(30)         # Draw the base (30mm)
            .line(5, -10)      # Draw right side (10mm height)
            .hLine(-20)        # Draw top (20mm)
            .line(-5, -10)     # Draw left side (10mm height)
            .close()           # Close the shape
        )
    
        # Create second tier (smaller rectangle on top of trapezoid)
        result = (
            result
            .moveTo(-10, -12.5)  # Position for smaller rectangle
            .rect(20, 10)        # 20x10mm rectangle
        )
    
        # Extrude the entire profile to create the 3D tiered object (10mm height)
        result = result.extrude(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00675498/gpt_generated.stl')
