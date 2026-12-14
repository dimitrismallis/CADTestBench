import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        rect_length = 80.0
        rect_width = 20.0
        rect_height = 3.0  # small extrusion height
    
        cyl_radius = 3.0
        cyl_height = 10.0  # same extrusion amount as rectangle (or slightly taller to be visible)
        cyl_spacing = 9.0  # center-to-center spacing between cylinders
    
        # Create the base rectangle (extruded)
        base = cq.Workplane("XY").rect(rect_length, rect_width).extrude(rect_height)
    
        # Place two cylinders on one end of the rectangle
        # Rectangle spans from -rect_length/2 to +rect_length/2 in X
        # One end is at x = +rect_length/2
        # Place cylinders near that end, centered in Y
        cyl_x = rect_length / 2 - 8.0  # offset from the end
        cyl_y1 = -cyl_spacing / 2
        cyl_y2 = +cyl_spacing / 2
    
        # Add cylinder 1
        result = (
            base
            .faces(">Z")
            .workplane()
            .pushPoints([(cyl_x, cyl_y1), (cyl_x, cyl_y2)])
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00986814/gpt_generated.stl')
