import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    main_length = 0.982759
    main_width = 0.124138
    cut_length = 0.444828
    cut_width = main_width
    extrude_height = 0.827586
    height_offset = 0.077586

    # Start with the main rectangle on the XY plane, centered at (0,0)
    wp = cq.Workplane("XY")
    base = wp.rect(main_length, main_width).extrude(extrude_height)

    # Cutout: bottom left corner (along -X edge, full width)
    base = (
        base.faces("<Z")  # bottom face
        .workplane(centerOption="CenterOfBoundBox")
        .transformed(offset=(-main_length/2 + cut_length/2, 0, 0))
        .rect(cut_length, cut_width)
        .cutBlind(extrude_height)
    )

    # Cutout: bottom right corner (along +X edge, full width)
    base = (
        base.faces("<Z")  # bottom face
        .workplane(centerOption="CenterOfBoundBox")
        .transformed(offset=(main_length/2 - cut_length/2, 0, 0))
        .rect(cut_length, cut_width)
        .cutBlind(extrude_height)
    )

    # Translate the object up by height_offset in Z
    base = base.translate((0, 0, height_offset))

    return base

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00984234/gpt_generated.stl')