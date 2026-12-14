import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create square block
        block = (
            cq.Workplane("XY")
            .rect(50, 50)  # 50mm square
            .extrude(20)   # 20mm height
        )
    
        # Add center hole
        block_with_hole = (
            block.faces(">Z")  # Select top face
            .workplane()
            .circle(15)        # 15mm diameter hole
            .cutThruAll()      # Cut through entire block
        )
    
        # Create pipe (annular ring) that sticks out
        pipe = (
            block_with_hole.faces(">Z")  # Select top face again
            .workplane()
            .circle(15)        # Inner diameter (same as hole)
            .circle(20)        # Outer diameter (5mm larger)
            .extrude(25)       # Extrude pipe taller than block (25mm)
            .edges("|Z")       # Select vertical edges
            .fillet(1)         # Add 1mm fillet to pipe's outer edge
        )
    
        return pipe
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00681399/gpt_generated.stl')
