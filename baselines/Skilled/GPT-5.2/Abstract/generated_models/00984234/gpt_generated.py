
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    w = 80.0          # overall width (X)
    h = 50.0          # overall height (Y)
    cut_w = 12.0      # corner cutout width
    cut_h = 10.0      # corner cutout height
    thickness = 4.0   # extrusion height (Z)

    # --- Base sketch: rectangle with two bottom-corner cutouts ---
    # Main rectangle centered at origin; bottom edge at y = -h/2
    # Cutouts are placed at bottom-left and bottom-right corners.
    sketch = (
        cq.Workplane("XY")
        .rect(w, h)
        # bottom-left cutout
        .center(-w/2 + cut_w/2, -h/2 + cut_h/2)
        .rect(cut_w, cut_h)
        # bottom-right cutout
        .center(w - cut_w, 0)  # move from left cutout center to right cutout center
        .rect(cut_w, cut_h)
        .reset()  # reset 2D origin (not strictly required, but keeps things clean)
    )

    # Extrude and cut the two small rectangles from the main body
    final_result = (
        sketch
        .extrude(thickness)
        .faces(">Z").workplane()
        .pushPoints([
            (-w/2 + cut_w/2, -h/2 + cut_h/2),
            ( w/2 - cut_w/2, -h/2 + cut_h/2),
        ])
        .rect(cut_w, cut_h)
        .cutBlind(thickness)  # cut down through the full thickness
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00984234/gpt_generated.stl")