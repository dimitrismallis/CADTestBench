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
        # Base dimensions
        base_width = 40.0
        base_length = 60.0
        base_height = 5.0
    
        # Create base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(base_width, base_length)
            .extrude(base_height)
            .edges("|Z")
            .fillet(1.0)  # Add fillets to base edges
    
            # Create through hollow in center (half size)
            .faces(">Z")
            .workplane()
            .rect(base_width/2, base_length/2)
            .cutThruAll()  # Cut all the way through
    
            # Add center platform (3/4 size, 1/4 height)
            .faces(">Z")
            .workplane()
            .rect(base_width*0.75, base_length*0.75)
            .extrude(base_height/4)
            .edges("|Z")
            .fillet(0.5)  # Add fillets to platform edges
    
            # Add two small rectangles on sides
            .faces(">Z")
            .workplane()
            .transformed(offset=(base_width*0.25, -base_length*0.2, 0))
            .rect(4.0, 2.0)
            .extrude(1.5)
            .edges("|Z")
            .fillet(0.3)
            .faces(">Z")
            .workplane()
            .transformed(offset=(-base_width*0.25, -base_length*0.2, 0))
            .rect(4.0, 2.0)
            .extrude(1.5)
            .edges("|Z")
            .fillet(0.3)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00522865/gpt_generated.stl')
