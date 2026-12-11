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
        # Create a rectangular base
        result = (
            cq.Workplane("XY")
            .rect(50, 30)  # 50mm wide, 30mm tall rectangle
            .extrude(10)   # Extrude to 10mm height
            .faces(">Z")   # Select top face
            .workplane()   # Create workplane on top face
            .circle(15)    # Large center circle (15mm radius)
            .cutThruAll()  # Cut through entire part
            .workplane()   # Reset workplane to same position
            .pushPoints([(-20, 0), (20, 0)])  # Points for small circles (left and right)
            .circle(5)     # Small circles (5mm radius)
            .cutThruAll()  # Cut through entire part
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00034239/gpt_generated.stl')
