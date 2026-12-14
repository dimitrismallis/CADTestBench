import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create table top with filleted edges
        table = (
            cq.Workplane("XY")
            .box(100, 60, 5)  # 100mm long, 60mm wide, 5mm thick
            .edges("|Z")
            .fillet(2)  # Add 2mm fillet to vertical edges
        )
    
        # Create legs at each corner (inset 10mm from edges)
        leg_positions = (
            table.faces("<Z")
            .workplane()
            .rect(80, 40, forConstruction=True)  # Smaller rectangle for leg placement
            .vertices()
        )
    
        # Create legs with chamfered bottoms
        legs = (
            leg_positions
            .box(8, 8, 70)  # 8x8mm legs, 70mm tall
            .faces("<Z")
            .edges()
            .chamfer(1)  # 1mm chamfer on bottom edges
        )
    
        return table.union(legs)  # Combine table top and legs
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00001817/gpt_generated.stl')
