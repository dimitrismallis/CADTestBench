import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-3
    
        # Parameters (units as given)
        length_x = 0.9
        width_y = 1.5
        height_z = 0.75
    
        hole_d = 0.45
        hole_r = hole_d / 2.0
    
        # Hole offset from center toward left (-X)
        offset_left_x = 0.075  # hole axis x = -0.075
    
        # --- Step 1: Base rectangular solid ---
        result = cq.Workplane("XY").box(length_x, width_y, height_z, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = length_x * width_y * height_z
        print("[Step 1 - Base box]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb1.xlen:.4f},{bb1.ylen:.4f},{bb1.zlen:.4f}) expected=({length_x:.4f},{width_y:.4f},{height_z:.4f})")
        print(f"  Volume={vol1:.6f} expected={exp_vol1:.6f}")
        print(f"  Faces={result.faces().size()} expected=6")
        print("  " + ("PASS" if (abs(bb1.xlen-length_x) < TOL and abs(bb1.ylen-width_y) < TOL and abs(bb1.zlen-height_z) < TOL) else "MISMATCH: base box dims"))
    
        # --- Step 2: Through-hole on top face, offset left ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(-offset_left_x, 0)
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        hole_vol = math.pi * (hole_r ** 2) * height_z
        exp_vol2 = exp_vol1 - hole_vol
        cyl_faces_wp = result.faces("%Cylinder")
        cyl_faces_n = cyl_faces_wp.size()
        print("[Step 2 - Hole]")
        print(f"  BoundingBox (xlen,ylen,zlen)=({bb2.xlen:.4f},{bb2.ylen:.4f},{bb2.zlen:.4f}) expected unchanged=({length_x:.4f},{width_y:.4f},{height_z:.4f})")
        print(f"  Volume={vol2:.6f} expected~={exp_vol2:.6f} (base - cylinder)")
        print(f"  Cylindrical faces={cyl_faces_n} expected=1")
        print("  " + ("PASS" if (abs(bb2.xlen-length_x) < TOL and abs(bb2.ylen-width_y) < TOL and abs(bb2.zlen-height_z) < TOL and cyl_faces_n == 1) else "MISMATCH: hole step"))
    
        # --- Step 3: Inspect cylindrical face bounding box to infer hole axis location ---
        cyl_face = cyl_faces_wp.val()
        cbb = cyl_face.BoundingBox()
        axis_x = (cbb.xmin + cbb.xmax) / 2.0
        axis_y = (cbb.ymin + cbb.ymax) / 2.0
        cyl_zmin, cyl_zmax = cbb.zmin, cbb.zmax
        cyl_d_est_x = cbb.xlen
        cyl_d_est_y = cbb.ylen
    
        print("[Step 3 - Cylindrical face inspection]")
        print(f"  Cyl face axis approx: x={axis_x:.4f} expected={-offset_left_x:.4f}, y={axis_y:.4f} expected=0.0000")
        print(f"  Cyl face z-span: zmin={cyl_zmin:.4f}, zmax={cyl_zmax:.4f} expected about [-{height_z/2:.4f}, +{height_z/2:.4f}]")
        print(f"  Cyl face diameter estimates: dx={cyl_d_est_x:.4f}, dy={cyl_d_est_y:.4f} expected about {hole_d:.4f}")
        ok_axis = (abs(axis_x + offset_left_x) < 5*TOL and abs(axis_y - 0.0) < 5*TOL)
        ok_diam = (abs(cyl_d_est_x - hole_d) < 5*TOL and abs(cyl_d_est_y - hole_d) < 5*TOL)
        ok_zspan = (abs(cyl_zmin + height_z/2) < 5*TOL and abs(cyl_zmax - height_z/2) < 5*TOL)
        print("  " + ("PASS" if (ok_axis and ok_diam and ok_zspan) else "MISMATCH: cyl face location/size/span"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - length_x) < TOL, f"Overall X length: expected {length_x}, got {bb.xlen}"
        assert abs(bb.ylen - width_y) < TOL, f"Overall Y width: expected {width_y}, got {bb.ylen}"
        assert abs(bb.zlen - height_z) < TOL, f"Overall Z height: expected {height_z}, got {bb.zlen}"
    
        # Hole presence
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Volume check
        expected_vol = exp_vol1 - hole_vol
        rel_err = abs(solid.Volume() - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol}, got {solid.Volume()} (rel err {rel_err:.4%})"
    
        # Hole axis location & diameter from cylindrical face bounding box
        cyl_face2 = result.faces("%Cylinder").val()
        cbb2 = cyl_face2.BoundingBox()
        axis_x2 = (cbb2.xmin + cbb2.xmax) / 2.0
        axis_y2 = (cbb2.ymin + cbb2.ymax) / 2.0
        assert abs(axis_x2 - (-offset_left_x)) < 5*TOL, f"Hole axis X: expected {-offset_left_x}, got {axis_x2}"
        assert abs(axis_y2 - 0.0) < 5*TOL, f"Hole axis Y: expected 0.0, got {axis_y2}"
        assert abs(cbb2.xlen - hole_d) < 5*TOL, f"Hole diameter (x-span): expected {hole_d}, got {cbb2.xlen}"
        assert abs(cbb2.ylen - hole_d) < 5*TOL, f"Hole diameter (y-span): expected {hole_d}, got {cbb2.ylen}"
    
        # Hole should be through the full height (cyl face z-span should match solid z-span)
        assert abs(cbb2.zmin - (-height_z/2)) < 5*TOL, f"Hole zmin: expected {-height_z/2}, got {cbb2.zmin}"
        assert abs(cbb2.zmax - (height_z/2)) < 5*TOL, f"Hole zmax: expected {height_z/2}, got {cbb2.zmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670231/gpt_generated.stl')
