import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _safe_volume(shape) -> float:
        """Return Volume() if available/meaningful; otherwise 0.0."""
        try:
            return float(shape.Volume())
        except Exception:
            return 0.0
    
    
    def _print_state(tag: str, wp: cq.Workplane, expected_dims=None, expected_vol=None, check_volume=True):
        shape = wp.val()
        bb = shape.BoundingBox()
        vol = _safe_volume(shape)
        faces = wp.faces().size()
        edges = wp.edges().size()
        solids = wp.solids().size()
    
        print(f"[{tag}] Solids: {solids}, Faces(sel): {faces}, Edges(sel): {edges}, Stack size: {wp.size()}")
        print(
            f"[{tag}] BoundingBox (xlen,ylen,zlen): "
            f"{bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}  | "
            f"mins=({bb.xmin:.6f},{bb.ymin:.6f},{bb.zmin:.6f}) "
            f"maxs=({bb.xmax:.6f},{bb.ymax:.6f},{bb.zmax:.6f})"
        )
        print(f"[{tag}] Volume (if applicable): {vol:.9f}")
    
        ok = True
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok_dims = (abs(bb.xlen - ex) < 1e-6) and (abs(bb.ylen - ey) < 1e-6) and (abs(bb.zlen - ez) < 1e-6)
            print(f"[{tag}] Expected dims (xlen,ylen,zlen): {ex}, {ey}, {ez}")
            print(f"[{tag}] Dims check: {'PASS' if ok_dims else 'MISMATCH'}")
            ok = ok and ok_dims
    
        # Only check volume when asked AND when a solid exists.
        if check_volume and expected_vol is not None and solids > 0:
            ok_vol = abs(vol - expected_vol) / (expected_vol if expected_vol else 1.0) < 1e-6
            print(f"[{tag}] Expected volume: {expected_vol:.9f}")
            print(f"[{tag}] Volume check: {'PASS' if ok_vol else 'MISMATCH'}")
            ok = ok and ok_vol
        elif expected_vol is not None and (not check_volume or solids == 0):
            print(f"[{tag}] Expected volume: {expected_vol:.9f} (SKIPPED: not a solid yet)")
    
        print(f"[{tag}] Overall: {'PASS' if ok else 'MISMATCH'}")
    
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        base = 0.75
        height = 0.75
        thickness = 0.03
        area_tri = 0.5 * base * height
        expected_volume = area_tri * thickness
    
        # --- Step 1: Create right-triangle wire on ZX plane (2D) ---
        # On plane "ZX": workplane x-axis corresponds to global Z, and y-axis corresponds to global X.
        tri_wire = (
            cq.Workplane("ZX")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        # At this stage it's a closed wire (no solid); volume/face counts are not meaningful.
        _print_state(
            "Step 1 - Triangle wire (on ZX plane)",
            tri_wire,
            expected_dims=(height, 0.0, base),  # global (X,Y,Z) extents: X=height, Y=0, Z=base
            expected_vol=0.0,
            check_volume=False
        )
        print(f"[Step 1 - Triangle wire (on ZX plane)] Edges on stack: {tri_wire.edges().size()} (expected: 3)")
        print(
            f"[Step 1 - Triangle wire (on ZX plane)] "
            f"{'PASS' if tri_wire.edges().size() == 3 else 'MISMATCH'}: edge count"
        )
    
        # --- Step 2: Extrude to thickness along +Y (normal of ZX plane) ---
        prism = tri_wire.extrude(thickness)
    
        # --- Debug: Step 2 ---
        _print_state(
            "Step 2 - Extruded prism (thickness along Y)",
            prism,
            expected_dims=(height, thickness, base),
            expected_vol=expected_volume,
            check_volume=True
        )
        print(f"[Step 2 - Extruded prism (thickness along Y)] Planar faces: {prism.faces('%Plane').size()} (expected: 5)")
        print(f"[Step 2 - Extruded prism (thickness along Y)] Cylindrical faces: {prism.faces('%Cylinder').size()} (expected: 0)")
    
        # --- Step 3: Translate to center along Y-axis ---
        result = prism.translate((0, -thickness / 2.0, 0))
    
        # --- Debug: Step 3 ---
        _print_state(
            "Step 3 - Centered along Y (translated)",
            result,
            expected_dims=(height, thickness, base),
            expected_vol=expected_volume,
            check_volume=True
        )
        c = cq.Shape.centerOfMass(result.val())
        bb = result.val().BoundingBox()
        print(f"[Step 3 - Centered along Y (translated)] Center of mass: ({c.x:.9f}, {c.y:.9f}, {c.z:.9f}) (expected y≈0)")
        print(
            f"[Step 3 - Centered along Y (translated)] Y min/max: {bb.ymin:.9f}, {bb.ymax:.9f} "
            f"(expected: {-thickness/2:.9f}, {thickness/2:.9f})"
        )
        print(
            f"[Step 3 - Centered along Y (translated)] "
            f"{'PASS' if abs(c.y) < 1e-9 else 'MISMATCH'}: center along Y"
        )
    
        # --- Final object verification ---
        TOL = 1e-6
    
        final = result.val()
        bb = final.BoundingBox()
        vol = final.Volume()
        com = cq.Shape.centerOfMass(final)
    
        # Overall dimensions: should span X=0..0.75, Z=0..0.75, Y=-0.015..+0.015
        assert abs(bb.xlen - height) < TOL, f"X extent: expected {height}, got {bb.xlen}"
        assert abs(bb.zlen - base) < TOL, f"Z extent: expected {base}, got {bb.zlen}"
        assert abs(bb.ylen - thickness) < TOL, f"Y extent(thickness): expected {thickness}, got {bb.ylen}"
    
        assert abs(bb.xmin - 0.0) < TOL and abs(bb.xmax - height) < TOL, (
            f"X min/max: expected (0, {height}), got ({bb.xmin}, {bb.xmax})"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - base) < TOL, (
            f"Z min/max: expected (0, {base}), got ({bb.zmin}, {bb.zmax})"
        )
        assert abs(bb.ymin + thickness / 2.0) < TOL and abs(bb.ymax - thickness / 2.0) < TOL, (
            f"Y min/max: expected ({-thickness/2}, {thickness/2}), got ({bb.ymin}, {bb.ymax})"
        )
    
        # Volume
        assert abs(vol - expected_volume) / expected_volume < 1e-6, (
            f"Volume: expected {expected_volume}, got {vol}"
        )
    
        # Orientation/centering: COM y should be ~0
        assert abs(com.y - 0.0) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
    
        # Topology expectations for a triangular prism: 5 planar faces, 0 cylindrical faces, 1 solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == 5, f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00675092/gpt_generated.stl')
