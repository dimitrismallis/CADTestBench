import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create main rectangle and extrude to make a solid
        result = (
            cq.Workplane("XY")
            # Main rectangle and initial extrusion
            .rect(50, 30)
            .extrude(5)  # Create initial solid
            # Select top face and create workplane
            .faces(">Z").workplane()
            # Create and cut bottom left corner
            .moveTo(-20, -15)
            .rect(10, 10)
            .cutThruAll()
            # Create and cut bottom right corner
            .moveTo(20, -15)
            .rect(10, 10)
            .cutThruAll()
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00984234/gpt_generated.stl')
