import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(wp: cq.Workplane):
        obj = wp.val()
        bb = obj.BoundingBox()
        return bb, obj.Volume(), wp.faces().size(), wp.edges().size(), wp.vertices().size()
    
    def create_cad() -> cq.Workplane:
        # --------------------
        # Parameters (units as given)
        # --------------------
        h1 = 0.242143
        h2 = 0.321568
        H_TOTAL = h1 + h2  # avoid floating-point representation mismatch
    
        d1 = 0.332143  # smaller hole diameter
        d2 = 0.728571  # larger hole diameter
    
        r1 = d1 / 2.0
        r2 = d2 / 2.0
    
        # Outer diameter not specified in prompt; choose a reasonable value
        # that is larger than the largest inner diameter.
        outer_d = 1.0
        outer_r = outer_d / 2.0
    
        # Tolerances for verification
        TOL = 1e-4
    
        # --------------------
        # Step 1: First half pipe segment (small hole), extrude h1
        # --------------------
        seg1 = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(r1)
            .extrude(h1)
        )
    
        # --- Debug: Step 1 ---
        bb, vol, nfaces, nedges, nverts = _bb_info(seg1)
        expected_vol1 = math.pi * (outer_r**2 - r1**2) * h1
        print("[Step 1 - Segment 1] BoundingBox (x,y,z lens): "
              f"{bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f} | expected z={h1:.6f}")
        print(f"[Step 1 - Segment 1] Volume: {vol:.9f} | expected ~{expected_vol1:.9f}")
        print(f"[Step 1 - Segment 1] Faces/Edges/Verts: {nfaces}/{nedges}/{nverts}")
        print("[Step 1 - Segment 1] "
              f"{'PASS' if abs(bb.zlen - h1) < TOL else 'MISMATCH: height incorrect'}")
    
        # --------------------
        # Step 2: Second half pipe segment (large hole), extrude h2 from top face
        # --------------------
        result = (
            seg1
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(outer_r)
            .circle(r2)
            .extrude(h2)
        )
    
        # --- Debug: Step 2 ---
        bb, vol, nfaces, nedges, nverts = _bb_info(result)
        expected_vol2 = expected_vol1 + math.pi * (outer_r**2 - r2**2) * h2
        print("[Step 2 - Segment 2 union] BoundingBox (x,y,z lens): "
              f"{bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f} | expected z={H_TOTAL:.6f}")
        print(f"[Step 2 - Segment 2 union] Volume: {vol:.9f} | expected ~{expected_vol2:.9f}")
        print(f"[Step 2 - Segment 2 union] Faces/Edges/Verts: {nfaces}/{nedges}/{nverts}")
        print("[Step 2 - Segment 2 union] "
              f"{'PASS' if abs(bb.zlen - H_TOTAL) < TOL else 'MISMATCH: total height incorrect'}")
    
        # --------------------
        # Final object verification
        # --------------------
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.zlen - H_TOTAL) < TOL, f"Total height: expected {H_TOTAL}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 1e-6, f"Expected base at z=0, got zmin={bb.zmin}"
        assert abs(bb.zmax - H_TOTAL) < TOL, f"Expected top at z={H_TOTAL}, got zmax={bb.zmax}"
    
        # Outer diameter checks (since we chose it parametrically)
        assert abs(bb.xlen - outer_d) < TOL, f"Outer diameter X: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Outer diameter Y: expected {outer_d}, got {bb.ylen}"
    
        # Volume check (tube1 + tube2)
        expected_total_vol = math.pi * (outer_r**2 - r1**2) * h1 + math.pi * (outer_r**2 - r2**2) * h2
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol if expected_total_vol != 0 else 0.0
        assert rel_err < 0.01, (
            f"Volume: expected ~{expected_total_vol}, got {actual_vol} (rel err {rel_err:.4f})"
        )
    
        # Check that we have exactly one solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Cylindrical faces: outer cylinder + two inner cylinders (one per segment) = 3
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Expected 3 cylindrical faces (1 outer + 2 inner), got {cyl_faces}"
    
        # Check hole diameters using circular edges on top and bottom openings.
        bottom_circles = result.faces("<Z").edges("%Circle")
        top_circles = result.faces(">Z").edges("%Circle")
    
        assert bottom_circles.size() >= 2, (
            f"Bottom face circle edges: expected >=2 (outer+inner), got {bottom_circles.size()}"
        )
        assert top_circles.size() >= 2, (
            f"Top face circle edges: expected >=2 (outer+inner), got {top_circles.size()}"
        )
    
        def edge_radius_from_bb(e):
            ebb = e.BoundingBox()
            return 0.25 * (ebb.xlen + ebb.ylen)  # average -> radius
    
        b_radii = sorted(edge_radius_from_bb(e) for e in bottom_circles.vals())
        t_radii = sorted(edge_radius_from_bb(e) for e in top_circles.vals())
    
        b_inner_r = b_radii[0]
        t_inner_r = t_radii[0]
    
        assert abs(b_inner_r - r1) < 5e-4, f"Bottom inner radius: expected {r1}, got {b_inner_r}"
        assert abs(t_inner_r - r2) < 5e-4, f"Top inner radius: expected {r2}, got {t_inner_r}"
    
        # Ensure axisymmetry / centeredness: center of mass should be on Z axis (x~0,y~0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"Center of mass not on Z axis: com=({com.x},{com.y},{com.z})"
    
        # Sanity: heights match sum of segments (relaxed tolerance)
        assert abs((h1 + h2) - H_TOTAL) < 1e-9, f"Segment heights sum mismatch: h1+h2={h1+h2}, H_TOTAL={H_TOTAL}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00039681/gpt_generated.stl')
