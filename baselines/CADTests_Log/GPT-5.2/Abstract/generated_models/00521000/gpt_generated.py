import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -----------------------
        # Parameters (mm)
        # -----------------------
        outer_d = 30.0
        ring_width = 3.0            # radial thickness (outer radius - inner radius) -> "small"
        inner_d = outer_d - 2 * ring_width
        height = 4.0                # axial thickness of the ring (also kept modest)
    
        hole_d = 2.0                # must be smaller than ring_width
        hole_r = hole_d / 2.0
    
        # Place 3 holes on an equilateral triangle (radius from center)
        # Keep them safely inside the annulus: inner_r + clearance < tri_r < outer_r - clearance
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
        clearance = 0.4
        tri_r = (inner_r + outer_r) / 2.0  # midline of ring
    
        # Sanity (not asserts yet; used for prints)
        hole_d_ok = hole_d < ring_width
    
        # -----------------------
        # Step 1: Create ring (tube) by subtracting inner cylinder from outer cylinder
        # -----------------------
        outer_cyl = cq.Workplane("XY").circle(outer_r).extrude(height)
        inner_cyl = cq.Workplane("XY").circle(inner_r).extrude(height)
        result = outer_cyl.cut(inner_cyl)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        expected_vol1 = math.pi * (outer_r**2 - inner_r**2) * height
        print("[Step 1 - Ring] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) "
              f"expected approx ({outer_d:.3f}, {outer_d:.3f}, {height:.3f})")
        print(f"[Step 1 - Ring] Volume: {solid1.Volume():.3f} expected {expected_vol1:.3f}")
        print(f"[Step 1 - Ring] Faces total: {result.faces().size()} (expect typically 4 for a simple tube)")
        print(f"[Step 1 - Ring] Cylindrical faces: {result.faces('%Cylinder').size()} expected 2 (inner+outer)")
        print(f"[Step 1 - Ring] PASS/MISMATCH dims: "
              f"{'PASS' if abs(bb1.xlen-outer_d) < 1e-2 and abs(bb1.ylen-outer_d) < 1e-2 and abs(bb1.zlen-height) < 1e-2 else 'MISMATCH'}")
        print(f"[Step 1 - Ring] PASS/MISMATCH volume: "
              f"{'PASS' if abs(solid1.Volume()-expected_vol1)/expected_vol1 < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Ring] Param check hole_d < ring_width: {hole_d:.3f} < {ring_width:.3f} => "
              f"{'PASS' if hole_d_ok else 'MISMATCH'}")
        print(f"[Step 1 - Ring] tri_r placement: inner_r+clr={inner_r+clearance:.3f}, tri_r={tri_r:.3f}, outer_r-clr={outer_r-clearance:.3f} "
              f"=> {'PASS' if (inner_r+clearance) < tri_r < (outer_r-clearance) else 'MISMATCH'}")
    
        # -----------------------
        # Step 2: Cut 3 small through-holes in a triangular formation
        # -----------------------
        # Equilateral triangle points (120° apart)
        pts = []
        for ang_deg in (90.0, 210.0, 330.0):  # rotated so one hole is "up" in +Y
            a = math.radians(ang_deg)
            pts.append((tri_r * math.cos(a), tri_r * math.sin(a)))
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(hole_d)   # default depth=None -> through the solid if on a face (CadQuery makes a through hole)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        cyl_faces2 = result.faces("%Cylinder").size()
        expected_holes_vol = 3 * math.pi * (hole_r**2) * height
        expected_vol2 = expected_vol1 - expected_holes_vol
        print("[Step 2 - 3 holes] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) expected unchanged ({outer_d:.3f}, {outer_d:.3f}, {height:.3f})")
        print(f"[Step 2 - 3 holes] Volume: {solid2.Volume():.3f} expected {expected_vol2:.3f} (ring - 3 cylinders)")
        print(f"[Step 2 - 3 holes] Faces total: {result.faces().size()}")
        print(f"[Step 2 - 3 holes] Cylindrical faces: {cyl_faces2} expected >= 5 (2 ring cylinders + 3 hole cylinders)")
        print(f"[Step 2 - 3 holes] PASS/MISMATCH dims: "
              f"{'PASS' if abs(bb2.xlen-outer_d) < 1e-2 and abs(bb2.ylen-outer_d) < 1e-2 and abs(bb2.zlen-height) < 1e-2 else 'MISMATCH'}")
        print(f"[Step 2 - 3 holes] PASS/MISMATCH volume: "
              f"{'PASS' if abs(solid2.Volume()-expected_vol2)/expected_vol2 < 0.03 else 'MISMATCH'}")
    
        # -----------------------
        # Final object verification (assertions)
        # -----------------------
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X size: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y size: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z size: expected {height}, got {bb.zlen}"
    
        # Parameter intent checks
        assert ring_width > 0, f"ring_width must be >0, got {ring_width}"
        assert hole_d < ring_width, f"Hole diameter must be smaller than ring width: hole_d={hole_d}, ring_width={ring_width}"
        assert inner_d > 0, f"Inner diameter must be >0, got {inner_d}"
        assert (inner_r + clearance) < tri_r < (outer_r - clearance), (
            f"Triangular hole radius must lie within ring material: "
            f"inner_r+clr={inner_r+clearance}, tri_r={tri_r}, outer_r-clr={outer_r-clearance}"
        )
    
        # Face type checks
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 5, f"Expected at least 5 cylindrical faces (2 ring + 3 holes), got {cyl_faces}"
    
        # Volume check (analytical expectation)
        expected_final_vol = expected_vol1 - expected_holes_vol
        rel_err = abs(solid.Volume() - expected_final_vol) / expected_final_vol
        assert rel_err < 0.03, f"Volume mismatch: expected ~{expected_final_vol}, got {solid.Volume()} (rel err {rel_err:.3f})"
    
        # Symmetry / centering check (ring should be centered at origin in XY; Z from 0..height)
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6, f"Center XY expected near (0,0), got ({c.x},{c.y})"
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - height) < TOL, f"Expected Z extents [0,{height}], got [{bb.zmin},{bb.zmax}]"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00521000/gpt_generated.stl')
