import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        W = 120.0          # overall width (X)
        H = 60.0           # overall height of U profile in sketch (Y)
        depth = 40.0       # extrusion thickness (Z)
    
        # Columns (legs) thicker than the top horizontal bridge thickness
        leg_thk = 16.0     # each upright column thickness in X
        bridge_thk = 12.0  # top bridge thickness in Y
    
        # Inner opening
        opening_w = W - 2 * leg_thk
        opening_h = H - bridge_thk  # opening stops at underside of bridge
    
        # Derived: inner rectangle center shift in Y so that:
        # inner top = +H/2 - bridge_thk, inner bottom = -H/2 (open to bottom)
        inner_center_y = -bridge_thk / 2.0
    
        # --- Step 1: Extrude outer rectangular block ---
        result = cq.Workplane("XY").rect(W, H).extrude(depth)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_vol1 = W * H * depth
        print("[Step 1 - Outer block] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f}) expected ({W:.2f}, {H:.2f}, {depth:.2f})")
        print(f"[Step 1 - Outer block] Volume: {solid.Volume():.2f} expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Outer block] Faces: {result.faces().size()} expected: 6")
        print(f"[Step 1 - Outer block] {'PASS' if (abs(bb.xlen-W)<1e-3 and abs(bb.ylen-H)<1e-3 and abs(bb.zlen-depth)<1e-3) else 'MISMATCH: dimensions off'}")
    
        # --- Step 2: Cut the inner opening through all (to form U-shape) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, inner_center_y)
            .rect(opening_w, opening_h)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_vol2 = (W * H - opening_w * opening_h) * depth
        print("[Step 2 - Inner cut to make U] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f}) expected ({W:.2f}, {H:.2f}, {depth:.2f})")
        print(f"[Step 2 - Inner cut to make U] Volume: {solid.Volume():.2f} expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Inner cut to make U] Faces: {result.faces().size()} (info; should be > 6 due to cutout)")
        print(f"[Step 2 - Inner cut to make U] Cylindrical faces: {result.faces('%Cylinder').size()} expected: 0")
        pass_dims2 = (abs(bb.xlen - W) < 1e-3 and abs(bb.ylen - H) < 1e-3 and abs(bb.zlen - depth) < 1e-3)
        pass_vol2 = abs(solid.Volume() - expected_vol2) / expected_vol2 < 1e-6
        print(f"[Step 2 - Inner cut to make U] {'PASS' if (pass_dims2 and pass_vol2) else 'MISMATCH: dims or volume off'}")
    
        # --- Step 3: Basic inspection counts (deterministic checks) ---
        # --- Debug: Step 3 ---
        planar_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        top_faces = result.faces(">Z").size()
        bottom_faces = result.faces("<Z").size()
        print(f"[Step 3 - Inspection] Planar faces: {planar_faces} (expected: all planar)")
        print(f"[Step 3 - Inspection] Cylindrical faces: {cyl_faces} expected: 0")
        print(f"[Step 3 - Inspection] Top faces (>Z): {top_faces} expected: 1")
        print(f"[Step 3 - Inspection] Bottom faces (<Z): {bottom_faces} expected: 1")
        print(f"[Step 3 - Inspection] {'PASS' if (cyl_faces==0 and top_faces==1 and bottom_faces==1) else 'MISMATCH: unexpected face types/counts'}")
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - W) < TOL, f"Overall X length: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y length: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Overall Z length: expected {depth}, got {bb.zlen}"
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # No curved faces
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check
        expected_vol = (W * H - opening_w * opening_h) * depth
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Symmetry about YZ plane (X=0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0 (symmetry), got {com.x}"
    
        # Requirement: columns wider than horizontal section
        assert leg_thk > bridge_thk, f"Columns must be wider than horizontal section: leg_thk={leg_thk}, bridge_thk={bridge_thk}"
    
        # Void check: a point in the opening should not be inside solid
        void_pt = (0.0, inner_center_y, depth / 2.0)
        assert not solid.isInside(void_pt, tolerance=1e-6), f"Expected opening void at {void_pt}, but point is inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00985066/gpt_generated.stl')
