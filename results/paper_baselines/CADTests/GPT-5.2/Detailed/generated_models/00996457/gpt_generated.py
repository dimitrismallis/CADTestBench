import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        R_big = 0.489821
        R_small = 0.319623
        x_offset = 0.260308  # distance between the two circle centers along X
        H = 0.006808
    
        cx = x_offset / 2.0
        centers = [(-cx, 0.0), (cx, 0.0)]
    
        # --- Step 1-2: Build 2D region (union of big circles minus union of small circles) ---
        sk = cq.Sketch()
        for (x, y) in centers:
            sk = sk.push([(x, y)]).circle(R_big, mode="a").reset()
        for (x, y) in centers:
            sk = sk.push([(x, y)]).circle(R_small, mode="s").reset()
    
        # --- Step 3: Extrude to create 3D solid ---
        result = cq.Workplane("XY").placeSketch(sk).extrude(H)
    
        # --- Final object verification ---
        TOL = 1e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_xlen = 2 * R_big + x_offset
        expected_ylen = 2 * R_big
        expected_zlen = H
    
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: 2 hole walls + 2 outer arc walls
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 4, f"Cylindrical faces: expected 4 (2 holes + 2 outer arcs), got {cyl_faces}"
    
        # Top and bottom faces should be single planar faces each
        assert result.faces(">Z").size() == 1, f"Top faces at >Z: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces at <Z: expected 1, got {result.faces('<Z').size()}"
        assert result.faces("%PLANE").size() >= 2, (
            f"Planar faces: expected at least 2 (top+bottom), got {result.faces('%PLANE').size()}"
        )
    
        # Hole void check: points at hole centers at mid-height must be outside the solid
        zmid = H / 2.0
        for (x, y) in centers:
            inside = solid.isInside((x, y, zmid), tolerance=1e-7)
            assert inside is False, f"Hole at ({x},{y}): expected point to be outside solid, got isInside={inside}"
    
        # Material check: point at origin (between the holes) should be inside
        origin_inside = solid.isInside((0.0, 0.0, zmid), tolerance=1e-7)
        assert origin_inside is True, f"Material at origin: expected point to be inside solid, got isInside={origin_inside}"
    
        # Volume check via analytic 2D area (union big - union small), then * H
        d = x_offset
        assert d <= 2 * R_big + 1e-12, f"Precondition: big circles must overlap/touch; d={d}, 2R={2*R_big}"
        assert d <= 2 * R_small + 1e-12, f"Precondition: small circles must overlap/touch; d={d}, 2r={2*R_small}"
    
        def intersection_area_equal_circles(R: float, dist: float) -> float:
            return (
                2.0 * R * R * math.acos(dist / (2.0 * R))
                - (dist / 2.0) * math.sqrt(max(0.0, 4.0 * R * R - dist * dist))
            )
    
        A_big_union = 2.0 * math.pi * R_big * R_big - intersection_area_equal_circles(R_big, d)
        A_small_union = 2.0 * math.pi * R_small * R_small - intersection_area_equal_circles(R_small, d)
        expected_area = A_big_union - A_small_union
    
        expected_vol = expected_area * H
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / max(expected_vol, 1e-12)
        assert rel_err < 5e-4, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Symmetry: COM should be centered in X and Y, and at mid-height
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0, got {com.y}"
        assert abs(com.z - zmid) < 1e-6, f"Center of mass Z: expected {zmid}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00996457/gpt_generated.stl')
