import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create base rectangle with filleted edges
        result = (
            cq.Workplane("XY")
            .rect(60, 40)  # 60mm x 40mm rectangle
            .extrude(10)   # 10mm thickness
            .edges("|Z")   # Select vertical edges
            .fillet(2)     # 2mm fillet
        )
    
        # Add corner cutouts
        result = (
            result.faces(">Z").workplane()  # Select top face
            .rect(50, 30, forConstruction=True)  # Construction rectangle for positioning
            .vertices()  # Select all four corners
            .rect(3, 3)  # 3mm x 3mm square at each corner
            .cutThruAll()  # Cut through entire thickness
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00670274/gpt_generated.stl')
