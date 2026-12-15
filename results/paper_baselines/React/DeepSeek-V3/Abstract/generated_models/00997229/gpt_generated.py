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
        # Create the wrench profile
        wrench = (
            cq.Workplane("XY")
            # Start with rectangular handle (100mm long, 8mm wide)
            .rect(100, 8)
            # Add smaller circle at one end (10mm diameter)
            .moveTo(-50, 0).circle(5)
            # Add larger circle at other end (15mm diameter)
            .moveTo(50, 0).circle(7.5)
            # Extrude to 5mm thickness
            .extrude(5)
        )
    
        # Add holes in the circular ends
        wrench = (
            wrench
            # Hole in smaller end (6mm diameter)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(-50, 0).hole(6)
            # Hole in larger end (10mm diameter)
            .moveTo(50, 0).hole(10)
        )
    
        return wrench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997229/gpt_generated.stl')
