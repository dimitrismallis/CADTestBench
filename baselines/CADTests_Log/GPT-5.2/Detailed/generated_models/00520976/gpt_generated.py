import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _print_state(tag: str, wp: cq.Workplane, expected_dims=None, expected_vol=None):
        solid = wp.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        faces = wp.faces().size()
        edges = wp.edges().size()
    
        print(f"[{tag}] BoundingBox (xlen,ylen,zlen)=({bb.xlen:.4f}, {bb.ylen:.4f}, {bb.zlen:.4f})")
        if expected_dims:
            ex, ey, ez = expected_dims
            ok_dims = (abs(bb.xlen - ex) < 1e-4 and abs(bb.ylen - ey) < 1e-4 and abs(bb.zlen - ez) < 1e-4)
            print(f"[{tag}] Expected dims=({ex:.4f}, {ey:.4f}, {ez:.4f}) => {'PASS' if ok_dims else 'MISMATCH'}")
        print(f"[{tag}] Volume={vol:.6f}")
        if expected_vol is not None:
            ok_vol = abs(vol - expected_vol) / max(1e-9, expected_vol) < 1e-4
            print(f"[{tag}] Expected volume={expected_vol:.6f} => {'PASS' if ok_vol else 'MISMATCH'}")
        print(f"[{tag}] Faces={faces}, Edges={edges}")
        print(f"[{tag}] Planar faces={wp.faces('%Plane').size()}, Cylindrical faces={wp.faces('%Cylinder').size()}")
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt)
        base_w = 0.75
        base_h = 0.75
        base_z = 0.25
    
        cut_w = 0.15
        cut_h = 0.15
        cut_depth = 0.5  # negative extrude amount (will cut down)
    
        # --- Step 1: Base block (0.75 x 0.75 x 0.25), centered on origin ---
        result = cq.Workplane("XY").box(base_w, base_h, base_z, centered=True)
    
        # --- Debug: Step 1 ---
        expected_base_vol = base_w * base_h * base_z
        _print_state(
            "Step 1 - Base block",
            result,
            expected_dims=(base_w, base_h, base_z),
            expected_vol=expected_base_vol
        )
    
        # --- Step 2: Cut out small top-right square by extruding downward 0.5 (through all) ---
        # Base top-right corner in XY (since centered): (base_w/2, base_h/2)
        # Place the cut square so its top-right corner is exactly at that point:
        # center of cut square = (base_w/2 - cut_w/2, base_h/2 - cut_h/2)
        cut_cx = base_w / 2 - cut_w / 2
        cut_cy = base_h / 2 - cut_h / 2
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cut_cx, cut_cy)
            .rect(cut_w, cut_h)
            .cutBlind(-cut_depth)  # negative: cut downward into the solid
        )
    
        # --- Debug: Step 2 ---
        # Since cut depth > part thickness, this is effectively a through-cut of height base_z.
        expected_cut_vol = cut_w * cut_h * base_z
        expected_final_vol = expected_base_vol - expected_cut_vol
        _print_state(
            "Step 2 - Corner cut",
            result,
            expected_dims=(base_w, base_h, base_z),
            expected_vol=expected_final_vol
        )
    
        # Additional debug check: whether the top-right corner point is now empty
        s = result.val()
        tr_point_top = (base_w/2 - 1e-6, base_h/2 - 1e-6, base_z/2 - 1e-6)
        print(f"[Step 2 - Corner cut] isInside near top-right corner? {s.isInside(tr_point_top)} (expected: False)")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - base_w) < TOL, f"X size: expected {base_w}, got {bb.xlen}"
        assert abs(bb.ylen - base_h) < TOL, f"Y size: expected {base_h}, got {bb.ylen}"
        assert abs(bb.zlen - base_z) < TOL, f"Z size: expected {base_z}, got {bb.zlen}"
    
        # Volume matches base minus missing corner prism
        expected_vol = expected_final_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Sanity: should still be one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Top face should still exist (but reduced area); bottom face should exist
        assert result.faces(">Z").size() == 1, f"Top faces at >Z: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces at <Z: expected 1, got {result.faces('<Z').size()}"
    
        # No cylindrical faces expected (only planar geometry)
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Containment checks: one point inside main body, one point in removed corner should be outside
        inside_point = (0.0, 0.0, 0.0)  # center should remain solid
        removed_corner_point = (base_w/2 - 1e-6, base_h/2 - 1e-6, 0.0)  # within cut prism
        assert solid.isInside(inside_point), f"Containment: expected inside at {inside_point}, got False"
        assert not solid.isInside(removed_corner_point), f"Containment: expected outside at {removed_corner_point}, got True"
    
        # Center of mass should shift slightly away from removed corner (toward negative X and/or negative Y)
        com = cq.Shape.centerOfMass(solid)
        assert com.x < 0, f"Center of mass x: expected < 0 due to removed +X corner, got {com.x}"
        assert com.y < 0, f"Center of mass y: expected < 0 due to removed +Y corner, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520976/gpt_generated.stl')
