import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _dbg_solid(tag: str, wp: cq.Workplane, expected_dims=None, expected_volume=None):
        obj = wp.val()
        bb = obj.BoundingBox()
        vol = obj.Volume()
    
        print(f"[{tag}] BoundingBox (xlen, ylen, zlen): ({bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f})")
        print(f"[{tag}] BoundingBox mins/maxs: "
              f"x=({bb.xmin:.3f},{bb.xmax:.3f}) y=({bb.ymin:.3f},{bb.ymax:.3f}) z=({bb.zmin:.3f},{bb.zmax:.3f})")
        print(f"[{tag}] Volume: {vol:.3f}")
        print(f"[{tag}] Faces: {wp.faces().size()}  Edges: {wp.edges().size()}  Vertices: {wp.vertices().size()}")
    
        ok = True
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok = ok and (abs(bb.xlen - ex) < 1e-3 and abs(bb.ylen - ey) < 1e-3 and abs(bb.zlen - ez) < 1e-3)
            print(f"[{tag}] Expected dims: ({ex:.3f}, {ey:.3f}, {ez:.3f})")
        if expected_volume is not None:
            ok = ok and (abs(vol - expected_volume) / max(expected_volume, 1e-9) < 1e-3)
            print(f"[{tag}] Expected volume: {expected_volume:.3f}")
    
        print(f"[{tag}] {'PASS' if ok else 'MISMATCH'}")
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 120.0   # length in X
        W = 30.0    # width in Y
        H = 12.0    # height in Z
        R = 6.0     # fillet radius on two corners of the +Y long edge
    
        TOL = 1e-2
    
        # --- Step 1: Sketch long rectangle (make a face) ---
        # Use .rect() then .extrude() later; the pending wire will become a face automatically on extrude.
        sketch = cq.Workplane("XY").rect(L, W)
    
        # --- Debug: Step 1 ---
        # This is not a solid yet; but wp.val() is a wire/face-like object and Volume() may be non-intuitive.
        # We will at least check bounding box and edge count here.
        obj1 = sketch.val()
        bb1 = obj1.BoundingBox()
        print(f"[Step 1 - 2D rectangle] BoundingBox (xlen,ylen,zlen): ({bb1.xlen:.3f},{bb1.ylen:.3f},{bb1.zlen:.3f}) "
              f"(expected {L:.3f},{W:.3f},~0)")
        print(f"[Step 1 - 2D rectangle] Edges: {sketch.edges().size()} (expected 4)")
        print(f"[Step 1 - 2D rectangle] Vertices: {sketch.vertices().size()} (expected 4)")
        print(f"[Step 1 - 2D rectangle] PASS/MISMATCH: "
              f"{'PASS' if abs(bb1.xlen-L)<1e-3 and abs(bb1.ylen-W)<1e-3 and sketch.edges().size()==4 else 'MISMATCH'}")
    
        # --- Step 2: Extrude to solid block ---
        base = sketch.extrude(H)
    
        # --- Debug: Step 2 ---
        expected_base_vol = L * W * H
        _dbg_solid("Step 2 - Extruded base block", base, expected_dims=(L, W, H), expected_volume=expected_base_vol)
        print(f"[Step 2 - Extruded base block] Cylindrical faces: {base.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 2 - Extruded base block] PASS/MISMATCH: "
              f"{'PASS' if base.faces('%Cylinder').size()==0 else 'MISMATCH'}")
    
        # --- Step 3: Fillet two corners along one long edge (+Y edge) ---
        # Select the two vertical edges at maximum Y (these are the two corners of the +Y long edge).
        # Intersect selectors: vertical edges (|Z) that are also at max Y (>Y)
        result = base.edges("|Z and >Y").fillet(R)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        print(f"[Step 3 - Fillet 2 corners] Selected vertical edges at >Y count: {base.edges('|Z and >Y').size()} (expected 2)")
        print(f"[Step 3 - Fillet 2 corners] BoundingBox (xlen,ylen,zlen): ({bb3.xlen:.3f},{bb3.ylen:.3f},{bb3.zlen:.3f}) "
              f"(expected {L:.3f},{W:.3f},{H:.3f})")
        print(f"[Step 3 - Fillet 2 corners] Cylindrical faces (fillets): {result.faces('%Cylinder').size()} (expected 2)")
        print(f"[Step 3 - Fillet 2 corners] PASS/MISMATCH: "
              f"{'PASS' if base.edges('|Z and >Y').size()==2 and abs(bb3.xlen-L)<1e-3 and abs(bb3.ylen-W)<1e-3 and abs(bb3.zlen-H)<1e-3 and result.faces('%Cylinder').size()==2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Dimensions unchanged by fillet
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Expect exactly 2 cylindrical faces (each filleted vertical edge yields a cylindrical face)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 2, f"Cylindrical faces: expected 2 (two corner fillets), got {cyl_count}"
    
        # Volume check: base volume minus 2*(removed volume per fillet)
        # For a rectangular prism, filleting a vertical edge of radius R removes a quarter-cylinder (R) segment:
        # removed cross-section area per edge = R^2 - (pi*R^2/4) = R^2*(1 - pi/4)
        # removed volume per edge = that area * H
        expected_vol = (L * W - 2.0 * (R * R * (1.0 - math.pi / 4.0))) * H
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.3%})"
    
        # Top/bottom faces exist and are planar
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
        assert result.faces("%Plane").size() >= 6, f"Planar faces: expected at least 6 total, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997681/gpt_generated.stl')
