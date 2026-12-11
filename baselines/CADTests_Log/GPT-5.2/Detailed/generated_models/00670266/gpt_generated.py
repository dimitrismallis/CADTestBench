import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 1.08869      # length in X
        W = 0.870954     # width in Y
        fillet_r = 0.217746
        H = 0.108869     # extrusion height in Z
    
        hole_d = 0.195965
        hole_r = hole_d / 2.0
        hole_offset_from_left = 0.228625  # from left edge (xmin) along +X
    
        # "Centered just below the top edges" -> place hole center just below top edge by its radius (tangent to top edge)
        hole_y_from_center = (W / 2.0) - hole_r
    
        # Convert "offset from left edge" to x coordinate relative to part center:
        hole_x_from_center = (-L / 2.0) + hole_offset_from_left
    
        TOL = 5e-4
    
        # --- Step 1: 2D profile using Sketch API (rectangle with filleted top corners only) ---
        sk = (
            cq.Sketch()
            .rect(L, W)
            .vertices(">Y").fillet(fillet_r)
        )
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Sketch] Created sketch: rectangle with top-corner fillets.")
        print(f"[Step 1 - Sketch] Intended L x W: {L} x {W}, fillet_r(top corners): {fillet_r}")
        print(f"[Step 1 - Sketch] PASS? {sk is not None}")
    
        # --- Step 2: Extrude sketch to thickness H ---
        result = cq.Workplane("XY").placeSketch(sk).extrude(H)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol_before_hole = solid.Volume()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected: x≈{L}, y≈{W}, z≈{H}")
        print(f"[Step 2 - Extrude] Volume: {vol_before_hole:.9f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}, Edges: {result.edges().size()}")
        print(f"[Step 2 - Extrude] PASS? {abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < 1e-6}")
    
        # --- Step 3: Add circular cutout (through-hole) on top face ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(hole_x_from_center, hole_y_from_center)])
            .hole(hole_d)
        )
    
        # --- Debug: Step 3 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        vol_after_hole = solid.Volume()
        cyl_faces = result.faces("%Cylinder").size()
        circ_edges = result.edges("%Circle").size()
        print(f"[Step 3 - Hole] Hole d={hole_d} at (x,y)=({hole_x_from_center:.6f}, {hole_y_from_center:.6f})")
        print(f"[Step 3 - Hole] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f} (should match Step 2)")
        print(f"[Step 3 - Hole] Volume after hole: {vol_after_hole:.9f} (delta={vol_before_hole - vol_after_hole:.9f})")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected >= 1)")
        print(f"[Step 3 - Hole] Circular edges: {circ_edges} (expected >= 2)")
        print(f"[Step 3 - Hole] PASS? {abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - H) < 1e-6 and cyl_faces >= 1 and circ_edges >= 2}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < 5e-6, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Hole feature checks
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Expected at least 1 cylindrical face for hole, got {cyl_faces}"
        circ_edges = result.edges("%Circle").size()
        assert circ_edges >= 2, f"Expected at least 2 circular edges for through-hole, got {circ_edges}"
    
        # Volume should decrease after hole
        assert vol_after_hole < vol_before_hole, (
            f"Volume should decrease after hole cut. Before={vol_before_hole}, after={vol_after_hole}"
        )
    
        # Hole placement check: X offset from left edge
        actual_offset_from_left = hole_x_from_center - bb.xmin
        assert abs(actual_offset_from_left - hole_offset_from_left) < 1e-6, (
            f"Hole X offset from left edge: expected {hole_offset_from_left}, got {actual_offset_from_left}"
        )
    
        # Hole placement check: near top edge in Y (tangent condition)
        actual_top_clearance = bb.ymax - hole_y_from_center
        assert abs(actual_top_clearance - hole_r) < 1e-6, (
            f"Hole center Y placement: expected top clearance {hole_r}, got {actual_top_clearance}"
        )
    
        # Material/void checks using isInside (robust)
        z_mid = bb.zmin + H / 2.0
    
        # A safe interior point away from the hole should be inside
        safe_pt = (bb.xmin + 0.05, bb.ymin + 0.05, z_mid)
        assert solid.isInside(safe_pt), f"Expected a safe interior point to be inside solid, but isInside False at {safe_pt}"
    
        # A point on the hole axis at mid-thickness should be outside (void)
        void_pt = (hole_x_from_center, hole_y_from_center, z_mid)
        assert (not solid.isInside(void_pt)), f"Expected hole-axis point to be outside (void), but isInside True at {void_pt}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670266/gpt_generated.stl')
