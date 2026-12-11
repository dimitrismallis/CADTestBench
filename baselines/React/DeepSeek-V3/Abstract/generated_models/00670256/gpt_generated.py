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
        # Create a vertical rectangular pipe with dimensions 50x30x20mm and 2mm wall thickness
        pipe = (
            cq.Workplane("XY")
            .box(20, 30, 50)  # Dimensions swapped to make height along Z-axis
            .faces("+Z or -Z")  # Select both top and bottom faces
            .shell(2)  # Shell with 2mm wall thickness
            .translate((0, 0, 10))  # Move up so bottom is at Z=0
        )
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670256/gpt_generated.stl')
