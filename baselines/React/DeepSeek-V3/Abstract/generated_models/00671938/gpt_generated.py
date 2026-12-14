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
        # Create a workplane on XY plane
        result = cq.Workplane("XY")
    
        # Draw two overlapping circles
        # First circle: radius 10mm centered at origin
        # Second circle: radius 8mm offset by 6mm in X direction
        result = (
            result
            .circle(10)  # First circle
            .center(6, 0)  # Move center for second circle
            .circle(8)  # Second circle
            .extrude(5)  # Extrude the combined profile to 5mm height
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00671938/gpt_generated.stl')
