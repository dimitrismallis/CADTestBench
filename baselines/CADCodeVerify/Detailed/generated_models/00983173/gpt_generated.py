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
        # Conversion factor
        inch = 25.4
    
        # Plate dimensions
        plate_size = 1.3125 * inch      # 33.3375 mm
        plate_thickness = 0.0625 * inch # 1.5875 mm
    
        # Hole parameters
        hole_d = 0.05 * inch            # 1.27 mm
        hole_offset = 0.125 * inch      # 3.175 mm from each edge (typical for "near corner")
    
        # Cylinder parameters
        cyl_outer_d = 1.0 * inch        # 25.4 mm
        cyl_inner_d = 0.9375 * inch     # 23.8125 mm
        cyl_height = 0.6875 * inch      # 17.4625 mm
    
        # Z translation
        z_translate = 0.03125 * inch    # 0.79375 mm
    
        # --- Plate with holes ---
        plate = (
            cq.Workplane("XY")
            .box(plate_size, plate_size, plate_thickness, centered=True)
            .faces(">Z").workplane()
            .pushPoints([
                ( (plate_size/2 - hole_offset),  (plate_size/2 - hole_offset)),
                (-(plate_size/2 - hole_offset),  (plate_size/2 - hole_offset)),
                ( (plate_size/2 - hole_offset), -(plate_size/2 - hole_offset)),
                (-(plate_size/2 - hole_offset), -(plate_size/2 - hole_offset)),
            ])
            .hole(hole_d)
        )
    
        # --- Hollow cylinder ---
        # Make outer cylinder, then cut inner
        cyl = (
            cq.Workplane("XY")
            .circle(cyl_outer_d/2)
            .circle(cyl_inner_d/2)
            .extrude(cyl_height)
        )
    
        # --- Combine: center cylinder on plate, so it passes through ---
        # Plate is centered at Z=0, thickness is small, so cylinder base at Z=0
        # Union the two
        assembly = plate.union(cyl)
    
        # --- Translate assembly in Z ---
        assembly = assembly.translate((0, 0, z_translate))
    
        return assembly
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00983173/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00983173/gpt_generated.step')
