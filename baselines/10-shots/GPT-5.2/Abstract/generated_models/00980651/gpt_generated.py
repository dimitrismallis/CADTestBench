
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    hex_flat_to_flat = 40.0   # size of hexagon across flats
    hex_height = 20.0         # extrusion height of hexagon
    cyl_clearance = 2.0       # cylinder is slightly smaller than hexagon (across flats)
    
    # Convert hex across-flats to circumradius (distance from center to vertex)
    # For a regular hexagon: across_flats = sqrt(3) * circumradius
    hex_R = hex_flat_to_flat / math.sqrt(3.0)
    
    # Cylinder radius chosen to be slightly smaller than the hexagon's inscribed circle radius
    # Inscribed circle radius (apothem) = across_flats / 2
    cyl_r = (hex_flat_to_flat / 2.0) - cyl_clearance
    cyl_height = hex_height / 2.0

    # Hexagon base
    hex_solid = (
        cq.Workplane("XY")
        .polygon(6, 2.0 * hex_R)   # polygon takes circumscribed diameter
        .extrude(hex_height)
    )

    # Cylinder on top, extruded to half the hex height
    cyl_solid = (
        hex_solid
        .faces(">Z").workplane()
        .circle(cyl_r)
        .extrude(cyl_height)
    )

    final_result = cyl_solid
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00980651/gpt_generated.stl")