import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions (in inches)
        plate_size = 1.3125
        plate_height = 0.0625
    
        hole_diameter = 0.05
        hole_radius = hole_diameter / 2
    
        # Corner hole positions (near corners, with small margin)
        corner_margin = 0.1
        corner_offset = plate_size / 2 - corner_margin  # ~0.55625"
    
        cyl_outer_diameter = 1.0
        cyl_inner_diameter = 0.9375
        cyl_outer_radius = cyl_outer_diameter / 2
        cyl_inner_radius = cyl_inner_diameter / 2
        cyl_height = 0.6875
    
        z_translation = 0.03125
    
        # --- Create the square plate ---
        plate = (
            cq.Workplane("XY")
            .rect(plate_size, plate_size)
            .extrude(plate_height)
        )
    
        # --- Add four corner holes to the plate ---
        corner_positions = [
            ( corner_offset,  corner_offset),
            (-corner_offset,  corner_offset),
            ( corner_offset, -corner_offset),
            (-corner_offset, -corner_offset),
        ]
    
        plate_with_holes = (
            plate
            .faces(">Z")
            .workplane()
            .pushPoints(corner_positions)
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # --- Create the hollow cylinder ---
        # Center the cylinder vertically at the plate midpoint (z = plate_height/2)
        # so it extends through the plate
        cyl_z_center = plate_height / 2  # 0.03125"
    
        # Create hollow cylinder as outer cylinder minus inner cylinder
        hollow_cyl = (
            cq.Workplane("XY", origin=(0, 0, cyl_z_center - cyl_height / 2))
            .circle(cyl_outer_radius)
            .extrude(cyl_height)
        )
    
        # Cut the inner hole to make it hollow
        hollow_cyl = (
            hollow_cyl
            .faces(">Z")
            .workplane()
            .circle(cyl_inner_radius)
            .cutThruAll()
        )
    
        # --- Combine plate and hollow cylinder ---
        assembly = plate_with_holes.union(hollow_cyl)
    
        # --- Translate the entire assembly in Z ---
        assembly = assembly.translate((0, 0, z_translation))
    
        return assembly
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00983173/gpt_generated.stl')
