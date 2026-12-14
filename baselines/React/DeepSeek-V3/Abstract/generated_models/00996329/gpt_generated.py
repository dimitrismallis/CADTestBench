import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create L-shaped bracket
        bracket = (
            cq.Workplane("XY")
            # Start with vertical leg (15mm tall, 3mm wide)
            .rect(3, 15)
            # Add horizontal leg (10mm long, 3mm wide) at top of vertical leg
            .moveTo(0, 7.5)  # Move to top of vertical leg
            .rect(10, 3, centered=(False, True))
            # Combine the two rectangles into one wire
            .consolidateWires()
            # Extrude to 2mm thickness
            .extrude(2)
        )
        return bracket
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00996329/gpt_generated.stl')
