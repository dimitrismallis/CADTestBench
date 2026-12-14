import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length1 = 20      # Length of first (small bore) section
    length2 = 20      # Length of second (large bore) section
    od1 = 18          # Outer diameter of first section (smaller)
    od2 = 24          # Outer diameter of second section (larger)
    id1 = 10          # Inner diameter of first half (smaller)
    id2 = 15          # Inner diameter of second half (larger, id1/id2 = 2/3)
    
    # Create first section (smaller outer and inner diameter)
    pipe = (
        cq.Workplane("XY")
        .circle(od1/2)
        .circle(id1/2)
        .extrude(length1)
    )
    
    # Create second section (larger outer and inner diameter), attached to first
    pipe = (
        pipe
        .faces(">Z")
        .workplane()
        .circle(od2/2)
        .circle(id2/2)
        .extrude(length2)
    )
    
    return pipe

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00039681/gpt_generated.stl')