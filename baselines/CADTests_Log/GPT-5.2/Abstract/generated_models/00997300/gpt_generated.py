import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _report(step_name: str, wp: cq.Workplane, expected_dims=None):
        solid = wp.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
    
        print(f"[{step_name}] BoundingBox (x,y,z): {bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f}")
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok = (abs(bb.xlen - ex) < 1e-3 and abs(bb.ylen - ey) < 1e-3 and abs(bb.zlen - ez) < 1e-3)
            print(f"[{step_name}] Expected dims (x,y,z): {ex:.3f}, {ey:.3f}, {ez:.3f}")
            print(f"[{step_name}] {'PASS' if ok else 'MISMATCH: overall dimensions differ from expected'}")
        print(f"[{step_name}] Volume: {vol:.3f}")
        print(f"[{step_name}] Faces: {faces}, Edges: {edges}")
        print(f"[{step_name}] Cylindrical faces: {wp.faces('%Cylinder').size()}")
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        cyl_d = 80.0          # main cylinder diameter
        cyl_h = 20.0          # short height
    
        center_hole_d = cyl_d / 8.0          # 1/8th of cylinder diameter
        small_hole_d = center_hole_d / 2.0   # "even smaller" holes
        bolt_circle_r = center_hole_d * 1.5  # radius for triangular pattern
    
        TOL = 1e-2
    
        # --- Step 1: Create the large short cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_d / 2.0)
    
        # --- Debug: Step 1 ---
        _report("Step 1 - Base cylinder", result, expected_dims=(cyl_d, cyl_d, cyl_h))
        expected_base_vol = math.pi * (cyl_d / 2.0) ** 2 * cyl_h
        print(f"[Step 1 - Base cylinder] Expected volume: {expected_base_vol:.3f}")
        print(
            f"[Step 1 - Base cylinder] "
            f"{'PASS' if abs(result.val().Volume()-expected_base_vol)/expected_base_vol < 1e-6 else 'MISMATCH: base cylinder volume unexpected'}"
        )
    
        # --- Step 2: Central through-hole (diameter = 1/8 of cylinder diameter) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(center_hole_d)
    
        # --- Debug: Step 2 ---
        _report("Step 2 - Add center through-hole", result, expected_dims=(cyl_d, cyl_d, cyl_h))
        cyl_faces_step2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Add center through-hole] Expected cylindrical faces ~2 (outer + center hole), got: {cyl_faces_step2}")
        print(f"[Step 2 - Add center through-hole] {'PASS' if cyl_faces_step2 >= 2 else 'MISMATCH: not enough cylindrical faces (hole may be missing)'}")
    
        # --- Step 3: Three smaller holes in triangular (120°) pattern around center ---
        pts = []
        for i in range(3):
            ang = math.radians(90 + i * 120)  # one point along +Y
            pts.append((bolt_circle_r * math.cos(ang), bolt_circle_r * math.sin(ang)))
    
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .hole(small_hole_d)
        )
    
        # --- Debug: Step 3 ---
        _report("Step 3 - Add 3 small through-holes", result, expected_dims=(cyl_d, cyl_d, cyl_h))
        cyl_faces_step3 = result.faces("%Cylinder").size()
        print(f"[Step 3 - Add 3 small through-holes] Expected cylindrical faces >= 5 (outer + 4 holes), got: {cyl_faces_step3}")
        print(f"[Step 3 - Add 3 small through-holes] {'PASS' if cyl_faces_step3 >= 5 else 'MISMATCH: hole cylindrical faces count too low'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - cyl_d) < TOL, f"Overall X size: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < TOL, f"Overall Y size: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_h) < TOL, f"Overall Z size: expected {cyl_h}, got {bb.zlen}"
    
        # Top/bottom planar faces should exist
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Cylindrical faces: outer curved face + 4 hole walls = at least 5 cylindrical faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 5, f"Cylindrical face count: expected at least 5 (outer + 4 holes), got {cyl_faces}"
    
        # Volume check (approx): subtract 1 center hole + 3 small holes from base cylinder
        base_vol = math.pi * (cyl_d / 2.0) ** 2 * cyl_h
        center_hole_vol = math.pi * (center_hole_d / 2.0) ** 2 * cyl_h
        small_holes_vol = 3.0 * math.pi * (small_hole_d / 2.0) ** 2 * cyl_h
        expected_vol = base_vol - center_hole_vol - small_holes_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Through-hole verification using isInside:
        # - Along the cylinder axis should be void (not inside solid)
        for z in (-cyl_h * 0.25, 0.0, cyl_h * 0.25):
            inside_axis = solid.isInside((0, 0, z), tolerance=1e-6)
            assert inside_axis is False, f"Center hole void check at z={z:.3f}: expected isInside False, got {inside_axis}"
    
        # - But a point slightly away from center (and not landing inside a small hole) should be material
        safe_r = (center_hole_d / 2.0) + 2.0
        inside_material = solid.isInside((safe_r, 0, 0), tolerance=1e-6)
        assert inside_material is True, f"Material check near center: expected isInside True, got {inside_material}"
    
        # Ensure the three small holes exist at their centers (void at z=0)
        for (x, y) in pts:
            inside = solid.isInside((x, y, 0), tolerance=1e-6)
            assert inside is False, f"Small hole at ({x:.3f},{y:.3f}) expected void (isInside False), got {inside}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997300/gpt_generated.stl')
