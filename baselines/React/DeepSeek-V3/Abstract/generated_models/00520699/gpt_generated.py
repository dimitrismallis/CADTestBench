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
        # Create spherical bulb
        bulb = cq.Workplane("XY").sphere(3)  # 3mm radius sphere
    
        # Create stem
        stem = (
            cq.Workplane("XY")
            .workplane(offset=-2)  # Start slightly below equator
            .rect(2, 30)  # 2mm wide, 30mm long rectangle
            .extrude(4)  # Extrude through bulb
        )
    
        # Combine and add fillet
        thermometer = (
            bulb.union(stem)
            .edges("|Z").fillet(0.3)  # Smooth transition
        )
    
        return thermometer
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520699/gpt_generated.stl')
