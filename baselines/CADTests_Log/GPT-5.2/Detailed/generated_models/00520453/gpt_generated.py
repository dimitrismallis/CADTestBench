import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_len = 0.95149
        tri_height = 0.15482
        extrude_len = 0.11183
        TOL = 1e-4
    
        # --- Step 1: Create 2D isosceles triangle as a closed wire on XY ---
        # Base centered on X: (-base/2, 0) to (+base/2, 0); apex at (0, height)
        profile_wire_wp = (
            cq.Workplane("XY")
            .moveTo(-base_len / 2.0, 0.0)
            .lineTo(base_len / 2.0, 0.0)
            .lineTo(0.0, tri_height)
            .close()
            .wire()
        )
    
        # --- Debug: Step 1 ---
        wire = profile_wire_wp.val()  # should be a single Wire
        bb1 = wire.BoundingBox()
        print(f"[Step 1 - Triangle wire] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Triangle wire] Expected: x={base_len:.6f}, y={tri_height:.6f}, z~0")
        print(f"[Step 1 - Triangle wire] Edges: {profile_wire_wp.edges().size()} (expected: 3)")
        pass1 = (abs(bb1.xlen - base_len) < 1e-6) and (abs(bb1.ylen - tri_height) < 1e-6) and (bb1.zlen < 1e-9)
        print(f"[Step 1 - Triangle wire] {'PASS' if pass1 else 'MISMATCH: wire extents or planarity wrong'}")
    
        # --- Step 2: Extrude the triangular wire to form a 3D prism ---
        # extrude consumes pending wires; profile_wire_wp already has a wire on the stack.
        result = profile_wire_wp.extrude(extrude_len)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        vol2 = solid.Volume()
        expected_vol = 0.5 * base_len * tri_height * extrude_len
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected dims: x={base_len:.6f}, y={tri_height:.6f}, z={extrude_len:.6f}")
        print(f"[Step 2 - Extrude] Volume: {vol2:.9f}, expected: {expected_vol:.9f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 5)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 5)")
        pass2 = (abs(bb2.xlen - base_len) < 1e-6) and (abs(bb2.ylen - tri_height) < 1e-6) and (abs(bb2.zlen - extrude_len) < 1e-6)
        print(f"[Step 2 - Extrude] {'PASS' if pass2 else 'MISMATCH: extrude dimensions wrong'}")
    
        # --- Final object verification ---
        bb = solid.BoundingBox()
    
        # Dimensions
        assert abs(bb.xlen - base_len) < TOL, f"Overall X: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - tri_height) < TOL, f"Overall Y: expected {tri_height}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_len) < TOL, f"Overall Z: expected {extrude_len}, got {bb.zlen}"
    
        # Positioning (should be centered in X, start at y=0 and z=0)
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected ~0, got {(bb.xmin + bb.xmax) / 2.0}"
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0, got {bb.ymin}"
        assert abs(bb.ymax - tri_height) < TOL, f"Y max: expected {tri_height}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_len) < TOL, f"Z max: expected {extrude_len}, got {bb.zmax}"
    
        # Volume
        expected_vol = 0.5 * base_len * tri_height * extrude_len
        rel_err = abs(solid.Volume() - expected_vol) / expected_vol
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {solid.Volume()} (rel err {rel_err})"
    
        # Topology: triangular prism has 5 faces (2 triangular + 3 rectangular), all planar
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 5, f"Face count: expected 5, got {result.faces().size()}"
        assert result.faces("|Z").size() == 2, f"Faces parallel to XY (|Z): expected 2, got {result.faces('|Z').size()}"
        assert result.faces("%Plane").size() == 5, f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Edge count: triangular prism has 9 edges (3 top, 3 bottom, 3 vertical)
        assert result.edges().size() == 9, f"Edge count: expected 9, got {result.edges().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520453/gpt_generated.stl')
