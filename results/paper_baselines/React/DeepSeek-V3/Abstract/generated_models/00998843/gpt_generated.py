import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Base dimensions
        base_length = 50
        base_width = 30
        top_length = 50  # Same length as base
        top_width = 20   # Smaller width than base
        height = 10      # Height for both tiers
        hole_diameter = 8
    
        # Create the base rectangle and extrude
        result = (
            cq.Workplane("XY")
            .rect(base_length, base_width)  # Base rectangle
            .extrude(height)                # Extrude base
    
            # Create smaller rectangle on top at one end
            .faces(">Z")                    # Select top face
            .workplane()                    # New workplane on top face
            .transformed(offset=(0, (base_width-top_width)/2, 0))  # Offset to one side
            .rect(top_length, top_width)    # Smaller rectangle
            .extrude(height)                # Extrude same height as base
    
            # Create centered hole through both tiers
            .faces(">Z")                    # Select top face of upper tier
            .workplane()                    # New workplane
            .circle(hole_diameter/2)        # Create circle for hole
            .cutThruAll()                   # Cut through all material
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00998843/gpt_generated.stl')
