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
        # Create a square with semicircle on top
        result = (
            cq.Workplane("XY")
            # Start with a square (20mm x 20mm)
            .rect(20, 20)
            # Add semicircle on top (radius = half of square width = 10mm)
            .moveTo(-10, 10)  # Move to top-left corner of square
            .threePointArc((0, 20), (10, 10))  # Create semicircle above square
            .close()  # Close the wire back to starting point
            # Extrude the combined profile to 10mm height
            .extrude(10)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00984488/gpt_generated.stl')
