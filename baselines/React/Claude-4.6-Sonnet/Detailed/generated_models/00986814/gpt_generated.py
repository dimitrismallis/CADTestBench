import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        length = 0.25
        width = 0.75
        height = 0.02
    
        cyl_diameter = 0.07
        cyl_radius = cyl_diameter / 2
        cyl_height = 0.04
    
        # Create the rectangular base
        base = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Place two cylinders on one end of the rectangle
        # The rectangle is centered at origin, so one end is at y = width/2 = 0.375
        # Place cylinders near that end, side by side along X axis
        # The rectangle width in X is 0.25, so cylinders fit within it
        # Place them symmetrically along X, near the +Y end
    
        # Y position: near the +Y end, offset inward by cyl_radius
        cyl_y = width / 2 - cyl_radius - 0.01
    
        # X positions: side by side, separated by diameter
        cyl_x1 = -cyl_radius - 0.005
        cyl_x2 = cyl_radius + 0.005
    
        # Add first cylinder
        result = (
            base
            .faces(">Z").workplane()
            .pushPoints([(cyl_x1, cyl_y), (cyl_x2, cyl_y)])
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00986814/gpt_generated.stl')
