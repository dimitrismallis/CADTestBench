import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define dimensions
        rect_length = 0.051687  # Shorter side
        rect_width = 0.120604   # Longer side
        trapezoid_base = rect_length  # Same as rectangle's shorter side
        trapezoid_top = 0.03    # Assumed top width for trapezoid
        trapezoid_height = 0.02 # Assumed height for trapezoid
        extrude_height = 0.75
    
        # Create rectangle (centered by default)
        result = cq.Workplane("XY").rect(rect_length, rect_width)
    
        # Create trapezoid points (isosceles trapezoid)
        offset = (trapezoid_base - trapezoid_top) / 2
        trapezoid_points = [
            (-trapezoid_base/2, rect_width/2),          # Bottom left (aligned with rectangle edge)
            (trapezoid_base/2, rect_width/2),           # Bottom right
            (trapezoid_top/2, rect_width/2 + trapezoid_height),  # Top right
            (-trapezoid_top/2, rect_width/2 + trapezoid_height)  # Top left
        ]
    
        # Add trapezoid to rectangle
        result = (
            result
            .moveTo(0, rect_width/2)  # Move to center of rectangle's top edge
            .polyline(trapezoid_points)  # Draw trapezoid
            .close()  # Close the shape
        )
    
        # Extrude the combined shape
        result = result.extrude(extrude_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00670457/gpt_generated.stl')
