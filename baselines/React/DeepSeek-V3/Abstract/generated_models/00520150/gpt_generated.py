import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Create improved L-shaped profile with fillet
        l_shape = (
            cq.Workplane("XY")
            .moveTo(0, 0)    # Start at origin
            .hLineTo(30)     # Right 30mm
            .vLineTo(15)     # Up 15mm
            .hLineTo(15)     # Left 15mm
            .vLineTo(30)     # Up 15mm more
            .hLineTo(0)      # Left 15mm back to start
            .close()         # Close the wire
            .extrude(10)     # Extrude 10mm tall
            .edges("|Z and <X and <Y")  # Select inside corner edges
            .fillet(5)       # Add 5mm fillet to inside corner
        )
        return l_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_140125/generated_models/00520150/gpt_generated.stl')
