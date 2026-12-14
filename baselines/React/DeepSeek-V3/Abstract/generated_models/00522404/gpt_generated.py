import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create a larger, thicker base with filleted edges
        base = (
            cq.Workplane("XZ")
            .rect(40, 40)  # 40mm square base (double original size)
            .extrude(10)   # 10mm thick base (double original thickness)
            .edges("|Y")   # Select vertical edges
            .fillet(2)     # Add 2mm fillet to base edges
        )
    
        # Create the pillar centered on the base
        pillar = (
            base.faces(">Y")  # Select the front face of the base
            .workplane()      # Create new workplane on this face
            .rect(20, 10)     # Same pillar dimensions (20x10mm)
            .extrude(100)     # 100mm tall pillar
        )
    
        return pillar
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00522404/gpt_generated.stl')
