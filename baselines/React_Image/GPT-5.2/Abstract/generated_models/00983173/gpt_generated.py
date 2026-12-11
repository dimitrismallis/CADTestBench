import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        plate_side = 40.0
        plate_thk  = 3.0
    
        hole_d = 2.0
        corner_margin = 4.0  # offset from each plate edge to the hole center
    
        tube_od = 18.0
        tube_id = 12.0
        tube_h  = 20.0  # taller than plate so it extends through
    
        # --- Base plate (square, slightly extruded) ---
        plate = cq.Workplane("XY").box(
            plate_side, plate_side, plate_thk,
            centered=(True, True, False)  # sits on Z=0
        )
    
        # --- Four small holes near corners (through plate) ---
        corner_pts = [
            ( plate_side/2 - corner_margin,  plate_side/2 - corner_margin),
            ( plate_side/2 - corner_margin, -plate_side/2 + corner_margin),
            (-plate_side/2 + corner_margin,  plate_side/2 - corner_margin),
            (-plate_side/2 + corner_margin, -plate_side/2 + corner_margin),
        ]
    
        plate = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(corner_pts)
            .hole(hole_d)  # through-hole
        )
    
        # --- Hollow cylinder (tube) that intersects the square in the middle and passes through it ---
        tube = (
            cq.Workplane("XY")
            .circle(tube_od / 2)
            .circle(tube_id / 2)
            .extrude(tube_h)  # extrudes from Z=0 to Z=tube_h
            .translate((0, 0, -(tube_h - plate_thk) / 2))  # center it around the plate thickness
        )
    
        result = plate.union(tube)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00983173/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00983173/gpt_generated.step')
