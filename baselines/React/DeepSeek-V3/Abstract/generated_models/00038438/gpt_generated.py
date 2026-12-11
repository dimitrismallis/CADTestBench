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
        # Create a proper rhombus with 60° and 120° angles using Sketch
        rhombus = (
            cq.Workplane("XY")
            .sketch()
            .trapezoid(10, 10, 60)  # Creates rhombus with sides=10mm and angle=60°
            .finalize()
            .extrude(5)  # Extrude 5mm height
        )
        return rhombus
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00038438/gpt_generated.stl')
