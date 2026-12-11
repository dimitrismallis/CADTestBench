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
        # Create a circular object with a centered hole
        result = (
            cq.Workplane("XY")  # Start on XY plane
            .circle(10)         # Draw base circle with radius 10mm
            .extrude(5)         # Extrude to 5mm height
            .faces(">Z")        # Select top face
            .workplane()        # Create workplane on top face
            .circle(5)          # Draw hole circle with radius 5mm (half of original)
            .cutThruAll()       # Cut hole through entire object
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670817/gpt_generated.stl')
