import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        rect_length = 80.0
        rect_width = 50.0
        rect_height = 10.0
    
        outer_radius = 15.0
        inner_radius = 10.0
        cylinder_height = 30.0
    
        # Create the rectangular base
        base = cq.Workplane("XY").rect(rect_length, rect_width).extrude(rect_height)
    
        # Create the hollow cylinder on top of the rectangle center
        # First, extrude the outer cylinder from the top face of the rectangle
        result = (
            base
            .faces(">Z").workplane()
            .circle(outer_radius).extrude(cylinder_height)
            # Now cut the inner hole through the cylinder and the base
            .faces(">Z").workplane()
            .circle(inner_radius).cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00521895/gpt_generated.stl')
