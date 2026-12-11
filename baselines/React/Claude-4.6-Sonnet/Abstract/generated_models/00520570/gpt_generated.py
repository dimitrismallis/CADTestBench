import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Isosceles trapezoid parameters
        bottom_width = 80.0   # longer parallel side
        top_width = 40.0      # shorter parallel side
        height = 50.0         # height of the trapezoid
        thickness = 5.0       # extrusion thickness
    
        # Calculate x offsets for the trapezoid vertices
        # Bottom base centered at origin, top base centered at origin
        half_bottom = bottom_width / 2
        half_top = top_width / 2
    
        # Define vertices of the isosceles trapezoid (in 2D, XY plane)
        # Bottom-left, Bottom-right, Top-right, Top-left
        pts = [
            (-half_bottom, 0),
            ( half_bottom, 0),
            ( half_top,    height),
            (-half_top,    height),
        ]
    
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .close()
            .extrude(thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520570/gpt_generated.stl')
