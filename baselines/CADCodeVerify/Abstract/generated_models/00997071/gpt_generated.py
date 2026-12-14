import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    main_w = 60
    main_h = 30
    tab_w = 16
    tab_h = 12
    thickness = 8
    hole_d = 18

    # Create the puzzle piece profile using Sketch API
    s = (
        cq.Sketch()
        .rect(main_w, main_h)
        # Right tab (attached to center of right long edge)
        .rect(tab_h, tab_w).moved((main_w/2 + tab_h/2, 0))
        # Left tab (attached to center of left long edge)
        .rect(tab_h, tab_w).moved((-main_w/2 - tab_h/2, 0))
    )

    # Extrude the sketch
    piece = cq.Workplane("XY").placeSketch(s).extrude(thickness)

    # Add a large circular hole at the center
    result = (
        piece
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .hole(hole_d)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997071/gpt_generated.stl')