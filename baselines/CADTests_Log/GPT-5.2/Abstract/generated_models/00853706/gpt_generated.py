import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        R1 = 30.0  # circumradius of base hex
        R2 = 22.0
        R3 = 16.0
        Rt = 11.0  # circumradius of triangle
    
        h1 = 6.0
        h2 = 4.5
        h3 = 3.2
        h4 = 2.2
    
        # Rotations to ensure vertices do not align between levels
        # (non-multiples of 60 deg relative between hexes; and triangle rotated too)
        ang1 = 0.0
        ang2 = 17.0
        ang3 = 41.0
        angT = 23.0
    
        def regular_polygon_points(n, R, rot_deg=0.0):
            rot = math.radians(rot_deg)
            return [(R * math.cos(2 * math.pi * k / n + rot),
                     R * math.sin(2 * math.pi * k / n + rot)) for k in range(n)]
    
        def expected_regular_polygon_xlen(n, R):
            # bounding box xlen for a regular n-gon centered at origin with circumradius R
            xs = [R * math.cos(2 * math.pi * k / n) for k in range(n)]
            return max(xs) - min(xs)
    
        def expected_regular_polygon_ylen(n, R):
            ys = [R * math.sin(2 * math.pi * k / n) for k in range(n)]
            return max(ys) - min(ys)
    
        # --- Step 1: Base hexagon prism ---
        pts1 = regular_polygon_points(6, R1, ang1)
        result = cq.Workplane("XY").polyline(pts1).close().extrude(h1)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        exp_xlen_1 = expected_regular_polygon_xlen(6, R1)
        exp_ylen_1 = expected_regular_polygon_ylen(6, R1)
        exp_vol_1 = (3 * math.sqrt(3) / 2) * (R1 ** 2) * h1  # area of regular hex with circumradius R: (3*sqrt(3)/2)*R^2
        print("[Step 1 - Base hex prism]")
        print(f"  BoundingBox: xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f} (expected zlen={h1:.3f})")
        print(f"  Expected XY bbox (unrotated): xlen~{exp_xlen_1:.3f}, ylen~{exp_ylen_1:.3f} (rotation may swap but should match these values)")
        print(f"  Volume={vol:.3f}, expected~{exp_vol_1:.3f}")
        print(f"  Faces={result.faces().size()}, Planar faces={result.faces('%Plane').size()}, Cyl faces={result.faces('%Cylinder').size()}")
        print(f"  {'PASS' if abs(bb.zlen - h1) < 1e-3 and result.faces('%Cylinder').size()==0 else 'MISMATCH: height or unexpected cylindrical faces'}")
    
        # --- Step 2: Second smaller rotated hexagon prism on top ---
        pts2 = regular_polygon_points(6, R2, ang2)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polyline(pts2).close()
            .extrude(h2)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        exp_vol_2 = exp_vol_1 + (3 * math.sqrt(3) / 2) * (R2 ** 2) * h2
        print("[Step 2 - 2nd hex on top]")
        print(f"  BoundingBox: xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f} (expected zlen={h1+h2:.3f})")
        print(f"  Volume={vol:.3f}, expected~{exp_vol_2:.3f}")
        print(f"  Faces={result.faces().size()}, Planar faces={result.faces('%Plane').size()}, Cyl faces={result.faces('%Cylinder').size()}")
        print(f"  {'PASS' if abs(bb.zlen - (h1+h2)) < 1e-3 else 'MISMATCH: total height after step 2'}")
    
        # --- Step 3: Third smaller rotated hexagon prism on top ---
        pts3 = regular_polygon_points(6, R3, ang3)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polyline(pts3).close()
            .extrude(h3)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        exp_vol_3 = exp_vol_2 + (3 * math.sqrt(3) / 2) * (R3 ** 2) * h3
        print("[Step 3 - 3rd hex on top]")
        print(f"  BoundingBox: xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f} (expected zlen={h1+h2+h3:.3f})")
        print(f"  Volume={vol:.3f}, expected~{exp_vol_3:.3f}")
        print(f"  Faces={result.faces().size()}, Planar faces={result.faces('%Plane').size()}, Cyl faces={result.faces('%Cylinder').size()}")
        print(f"  {'PASS' if abs(bb.zlen - (h1+h2+h3)) < 1e-3 else 'MISMATCH: total height after step 3'}")
    
        # --- Step 4: Triangle prism on top of third hex ---
        ptsT = regular_polygon_points(3, Rt, angT)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polyline(ptsT).close()
            .extrude(h4)
        )
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        exp_vol_4 = exp_vol_3 + (3 * math.sqrt(3) / 4) * (Rt ** 2) * h4  # area of equilateral triangle with circumradius R: (3*sqrt(3)/4)*R^2
        print("[Step 4 - Triangle on top]")
        print(f"  BoundingBox: xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f} (expected zlen={h1+h2+h3+h4:.3f})")
        print(f"  Volume={vol:.3f}, expected~{exp_vol_4:.3f}")
        print(f"  Solids={result.solids().size()}, Faces={result.faces().size()}, Planar faces={result.faces('%Plane').size()}, Cyl faces={result.faces('%Cylinder').size()}")
        print(f"  {'PASS' if result.solids().size()==1 and abs(bb.zlen - (h1+h2+h3+h4)) < 1e-3 else 'MISMATCH: solid count or total height'}")
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        total_h = h1 + h2 + h3 + h4
        assert abs(bb.zlen - total_h) < TOL, f"Overall height: expected {total_h}, got {bb.zlen}"
    
        # XY extents should match the base hex prism extents (since it's largest)
        # For a regular hex with circumradius R, bbox extents are:
        # xlen = 2R, ylen = sqrt(3)R when one vertex on +X (our ang1=0 does that).
        exp_x = 2 * R1
        exp_y = math.sqrt(3) * R1
        assert abs(bb.xlen - exp_x) < 0.2, f"Overall X bbox: expected ~{exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < 0.2, f"Overall Y bbox: expected ~{exp_y}, got {bb.ylen}"
    
        # Should be exactly one solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # No cylindrical faces expected (only planar and some ruled/planar side faces from extrusions, which are planar)
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check (approx, allow small tolerance due to geometric kernel)
        exp_total_vol = (
            (3 * math.sqrt(3) / 2) * (R1 ** 2) * h1 +
            (3 * math.sqrt(3) / 2) * (R2 ** 2) * h2 +
            (3 * math.sqrt(3) / 2) * (R3 ** 2) * h3 +
            (3 * math.sqrt(3) / 4) * (Rt ** 2) * h4
        )
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - exp_total_vol) / exp_total_vol
        assert rel_err < 0.02, f"Volume: expected ~{exp_total_vol:.3f}, got {actual_vol:.3f}, rel_err={rel_err:.4f}"
    
        # Ensure final top face exists and is planar and at max Z
        assert result.faces(">Z").size() >= 1, f"Top face selection: expected >=1 face, got {result.faces('>Z').size()}"
        assert result.faces(">Z").faces("%Plane").size() >= 1, "Top face should be planar"
    
        # Check center of mass is on Z axis (stacked symmetrically about origin in XY)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"Center of mass XY: expected (0,0), got ({com.x},{com.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00853706/gpt_generated.stl')
