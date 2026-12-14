import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    rect_length = 60   # length of rectangle (X direction)
    rect_width = 20    # width of rectangle (Y direction)
    rect_height = 20   # height of rectangular block (Z direction)
    
    trap_top = rect_length      # longer base of trapezium (matches rectangle length)
    trap_bottom = 30            # shorter base of trapezium
    trap_height = 25            # height of trapezoidal prism (Z direction)
    trap_depth = rect_width     # depth of trapezoidal prism (Y direction, matches base)
    
    # Create the rectangular base (lower tier)
    base = (
        cq.Workplane("XY")
        .box(rect_length, rect_width, rect_height, centered=(True, True, False))
    )
    
    # Trapezoidal prism (upper tier, inverted, placed on top, smaller base flush with one edge)
    # The longer base of the trapezoid aligns with the top face of the rectangle
    # The smaller base is attached to one edge of the rectangle (let's use the -Y edge)
    trap_profile = [
        (-trap_top/2, 0),                  # left, longer base (top of prism)
        (trap_top/2, 0),                   # right, longer base (top of prism)
        (trap_bottom/2, -trap_height),     # right, smaller base (bottom of prism)
        (-trap_bottom/2, -trap_height)     # left, smaller base (bottom of prism)
    ]
    
    # Place the trapezoidal prism so its smaller base is flush with the -Y edge of the rectangle's top face
    trap = (
        cq.Workplane("XY")
        .workplane(offset=rect_height)
        .transformed(offset=(0, -rect_width/2 + trap_depth/2, 0))
        .polyline(trap_profile)
        .close()
        .extrude(trap_depth, both=False)
    )
    
    # Combine base and trapezoidal prism
    result = base.union(trap)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681760/gpt_generated.stl')