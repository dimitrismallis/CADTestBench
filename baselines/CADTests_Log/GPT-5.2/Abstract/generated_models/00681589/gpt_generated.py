import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_info(shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen)
    
    
    def create_cad() -> cq.Workplane:
        # Parameters
        outer_r = 25.0
        inner_r = 11.0
        thickness = 8.0
        thin_z = 0.2  # thin extrusion used for centroiding
    
        # Non-uniform angular steps (degrees) summing to 360 over 10 vertices.
        # This ensures each vertex sits at a slightly different angular position.
        step_degs = [33, 39, 34, 38, 35, 37, 34, 39, 35, 36]
        assert sum(step_degs) == 360, "Internal: step_degs must sum to 360 degrees."
    
        # --- Step 1: Build star profile points with non-uniform angles ---
        pts = []
        ang = 90.0
        for i in range(10):
            r = outer_r if (i % 2 == 0) else inner_r
            a = math.radians(ang)
            pts.append((r * math.cos(a), r * math.sin(a)))
            ang += step_degs[i]
    
        # Create a thin solid as a reliable way to compute center of mass of the star area
        star_thin = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .polyline(pts[1:])
            .close()
            .extrude(thin_z)
        )
    
        s1 = star_thin.val()
        com1 = cq.Shape.centerOfMass(s1)  # Vector
    
        # Translate to center COM to (0,0) in XY; keep Z as-is
        star_thin_centered = star_thin.translate((-com1.x, -com1.y, 0))
    
        # --- Debug: Step 1 ---
        s1c = star_thin_centered.val()
        bb1, (x1, y1, z1) = _bb_info(s1c)
        com1c = cq.Shape.centerOfMass(s1c)
        print("[Step 1 - Star sketch (thin extrude), COM-centering]")
        print(f"  Initial COM: x={com1.x:.3f}, y={com1.y:.3f}, z={com1.z:.3f} (expected z ~ {thin_z/2:.3f})")
        print(f"  Centered COM: x={com1c.x:.3f}, y={com1c.y:.3f}, z={com1c.z:.3f} (expected x~0,y~0)")
        print(f"  BoundingBox lens: x={x1:.3f}, y={y1:.3f}, z={z1:.3f} (expected z ~ {thin_z})")
        print(f"  Faces: {star_thin_centered.faces().size()} (expected >= 6)")
        print(
            "  PASS/MISMATCH: "
            + ("PASS" if (abs(com1c.x) < 0.05 and abs(com1c.y) < 0.05 and abs(z1 - thin_z) < 0.02) else "MISMATCH")
        )
    
        # --- Step 2: Extrude the star to final thickness and apply the same XY centering translation ---
        # Build the final solid from the uncentered profile, then translate by -COM from thin solid
        result = (
            cq.Workplane("XY")
            .moveTo(pts[0][0], pts[0][1])
            .polyline(pts[1:])
            .close()
            .extrude(thickness)
            .translate((-com1.x, -com1.y, 0))
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2, (x2, y2, z2) = _bb_info(s2)
        com2 = cq.Shape.centerOfMass(s2)
        print("[Step 2 - Extruded star (COM-centered)]")
        print(f"  BoundingBox lens: x={x2:.3f}, y={y2:.3f}, z={z2:.3f} (expected z ~ {thickness})")
        print(f"  COM: x={com2.x:.3f}, y={com2.y:.3f}, z={com2.z:.3f} (expected x~0,y~0,z~{thickness/2:.3f})")
        print(f"  Volume: {s2.Volume():.3f} (expected > 0)")
        print(f"  Faces: {result.faces().size()} (expected >= 8 typically for a star prism)")
        print(f"  Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0)")
        print(
            "  PASS/MISMATCH: "
            + ("PASS" if (abs(z2 - thickness) < 1e-6 and abs(com2.x) < 0.05 and abs(com2.y) < 0.05) else "MISMATCH")
        )
    
        # --- Final object verification ---
        TOL = 1e-3
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        solid = result.val()
        bb = solid.BoundingBox()
        com = cq.Shape.centerOfMass(solid)
    
        # Thickness
        assert abs(bb.zlen - thickness) < TOL, f"Z thickness: expected {thickness}, got {bb.zlen}"
    
        # Centering (by COM in XY)
        assert abs(com.x) < 0.1, f"COM X: expected near 0, got {com.x}"
        assert abs(com.y) < 0.1, f"COM Y: expected near 0, got {com.y}"
        assert abs(com.z - thickness / 2) < 0.1, f"COM Z: expected near {thickness/2}, got {com.z}"
    
        # Top/bottom planar faces
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
        assert result.faces(">Z").faces("%Plane").size() == 1, "Top face should be planar"
        assert result.faces("<Z").faces("%Plane").size() == 1, "Bottom face should be planar"
    
        # No cylinders expected
        assert result.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        # Volume sanity
        vol = solid.Volume()
        bbox_vol = bb.xlen * bb.ylen * bb.zlen
        assert vol > 0, f"Volume: expected > 0, got {vol}"
        assert vol < bbox_vol, f"Volume: expected < bbox volume ({bbox_vol}), got {vol}"
    
        # Requirement: non-uniform angles at vertices
        assert len(set(step_degs)) > 1, f"Expected non-uniform angular steps, got: {step_degs}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00681589/gpt_generated.stl')
