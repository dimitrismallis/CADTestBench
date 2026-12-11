import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters for the isosceles trapezoid (2D, flat)
        bottom_base = 40.0
        top_base = 20.0
        height = 20.0
    
        # Calculate the offset for the top base to center it above the bottom base
        x_offset = (bottom_base - top_base) / 2
    
        # Define the four points of the isosceles trapezoid
        pts = [
            (0, 0),  # bottom left
            (bottom_base, 0),  # bottom right
            (bottom_base - x_offset, height),  # top right
            (x_offset, height)  # top left
        ]
    
        # Create the 2D isosceles trapezoid as a wire, then close it as a face and extrude
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(0.1)  # very thin, nearly 2D
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520570/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520570/gpt_generated.step')
