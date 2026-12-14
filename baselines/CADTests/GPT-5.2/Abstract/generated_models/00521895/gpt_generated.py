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
        plate_L = 80.0   # X length
        plate_W = 50.0   # Y width
        plate_H = 10.0   # Z thickness
    
        cyl_outer_d = 20.0
        cyl_inner_d = 12.0
        cyl_H = 15.0     # height above plate top
    
        assert cyl_inner_d < cyl_outer_d, "Inner diameter must be smaller than outer diameter"
    
        # --- Step 1: Create a rectangle on XY and extrude to form a base plate ---
        result = cq.Workplane("XY").rect(plate_L, plate_W).extrude(plate_H)
    
        # --- Step 2: Create a hollow cylinder centered on the plate (on the top face) ---
        # Create outer cylinder (boss)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(cyl_outer_d / 2.0)
            .extrude(cyl_H)
        )
    
        # Cut inner cylinder through the entire boss+plate from the top
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .hole(cyl_inner_d)  # through-all by default for hole()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: ring does not exceed plate in X/Y; overall Z includes boss height
        exp_x, exp_y, exp_z = plate_L, plate_W, plate_H + cyl_H
        assert abs(bb.xlen - exp_x) < TOL, f"BoundingBox X: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"BoundingBox Y: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"BoundingBox Z: expected {exp_z}, got {bb.zlen}"
    
        # Object should be centered on origin in X and Y, bottom at Z=0? (No: extrude from XY makes bottom at Z=0)
        assert abs(bb.xmin + plate_L/2.0) < TOL and abs(bb.xmax - plate_L/2.0) < TOL, \
            f"X centering: expected xmin {-plate_L/2.0}, xmax {plate_L/2.0}; got xmin {bb.xmin}, xmax {bb.xmax}"
        assert abs(bb.ymin + plate_W/2.0) < TOL and abs(bb.ymax - plate_W/2.0) < TOL, \
            f"Y centering: expected ymin {-plate_W/2.0}, ymax {plate_W/2.0}; got ymin {bb.ymin}, ymax {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - exp_z) < TOL, f"Z max: expected {exp_z}, got {bb.zmax}"
    
        # Volume check: plate + (annulus boss). Hole removes material through both plate and boss.
        plate_vol = plate_L * plate_W * plate_H
        ring_area = math.pi * ((cyl_outer_d/2.0)**2 - (cyl_inner_d/2.0)**2)
        ring_vol = ring_area * cyl_H
        # Hole through entire height removes inner circle area through (plate_H + cyl_H)
        hole_vol = math.pi * (cyl_inner_d/2.0)**2 * (plate_H + cyl_H)
        expected_vol = plate_vol + math.pi * (cyl_outer_d/2.0)**2 * cyl_H - hole_vol  # outer boss minus hole
        actual_vol = solid.Volume()
        # Relative tolerance (boolean ops can introduce tiny kernel differences)
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Feature topology checks:
        # - At least 2 cylindrical faces: inner through-hole + outer boss side
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >= 2 (hole + boss), got {cyl_faces}"
    
        # - Two planar faces parallel to XY at z=0 and z=max (bottom and very top)
        z_parallel_planar = result.faces("%Plane").faces("|Z").size()
        assert z_parallel_planar >= 2, f"Planar faces parallel to XY: expected >= 2, got {z_parallel_planar}"
    
        # Center of mass should lie on the Z axis due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
    
        # Sanity: point in the hole near centerline should be outside the solid
        assert not solid.isInside((0, 0, plate_H/2.0)), "Hole check: expected center point in plate thickness to be outside (in hole), but was inside"
    
        # Sanity: point in plate corner should be inside
        assert solid.isInside((plate_L/2.0 - 1.0, plate_W/2.0 - 1.0, plate_H/2.0)), \
            "Containment check: expected point in plate corner to be inside, but was outside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00521895/gpt_generated.stl')
