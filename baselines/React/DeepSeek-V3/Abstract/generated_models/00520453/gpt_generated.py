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
        # Create a proper isosceles triangle (base=10mm, height=20mm) and extrude it 5mm
        result = (
            cq.Workplane("XY")
            .moveTo(-5, 0)      # Start at left base point
            .lineTo(5, 0)       # Draw base (10mm wide)
            .lineTo(0, 20)      # Draw to apex (20mm height)
            .close()            # Close back to start
            .extrude(5)         # Extrude to 5mm thickness
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520453/gpt_generated.stl')
