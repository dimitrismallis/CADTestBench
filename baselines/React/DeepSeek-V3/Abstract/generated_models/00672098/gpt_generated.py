import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create the U-shaped object with improved proportions and fillets
        u_shape = (
            cq.Workplane("XY")
            # Create main rectangular block (30mm wide, 15mm tall, 8mm thick)
            .rect(30, 15)
            .extrude(8)
            # Create workplane on top face to cut the U shape
            .faces(">Z").workplane()
            # Draw smaller rectangle (15mm wide, 10mm tall) centered on right side
            .center(7.5, 0)
            .rect(15, 10)
            # Cut all the way through the block
            .cutThruAll()
            # Add fillets to inner corners
            .faces("<Z").edges("|Y").fillet(2)
        )
        return u_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00672098/gpt_generated.stl')
