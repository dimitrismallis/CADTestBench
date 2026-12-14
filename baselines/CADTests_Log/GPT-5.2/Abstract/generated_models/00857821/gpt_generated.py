import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-2
    
        # -----------------------------
        # Parameters
        # -----------------------------
        scale = 2.0          # scales the 2D heart curve (overall XY size)
        n_pts = 240          # curve sampling resolution
        thickness = 10.0     # extrusion height in +Z
    
        # -----------------------------
        # Step 1: Create 2D heart profile (wire -> face)
        # Using a classic parametric heart curve:
        # x = 16 sin^3(t)
        # y = 13 cos(t) - 5 cos(2t) - 2 cos(3t) - cos(4t)
        # Then scaled down/up and closed into a single wire.
        # -----------------------------
        pts = []
        for i in range(n_pts):
            t = 2.0 * math.pi * i / n_pts
            x = 16.0 * (math.sin(t) ** 3)
            y = 13.0 * math.cos(t) - 5.0 * math.cos(2.0 * t) - 2.0 * math.cos(3.0 * t) - 1.0 * math.cos(4.0 * t)
            pts.append((x * scale, y * scale))
    
        # Create a closed wire using a spline through sampled points
        heart_face_wp = (
            cq.Workplane("XY")
            .spline(pts)
            .close()
            .wire()     # ensure we have a wire on the stack
            .toPending() # keep as pending wire (robust for face creation)
            .extrude(0.01, combine=False)  # make a very thin solid to validate closure robustly
        )
    
        # --- Debug: Step 1 ---
        step1_shape = heart_face_wp.val()
        bb1 = step1_shape.BoundingBox()
        print("[Step 1 - Heart profile (thin validation extrude)]")
        print(f"  BoundingBox (xlen, ylen, zlen): ({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.4f})")
        print(f"  Expected: zlen ~ 0.01, x/y > 0")
        print(f"  Volume: {step1_shape.Volume():.4f} (expected > 0 if closed)")
        print(f"  Faces: {heart_face_wp.faces().size()} (expected >= 6 for a thin solid)")
        print(f"  PASS/MISMATCH: {'PASS' if bb1.zlen > 0 and step1_shape.Volume() > 0 else 'MISMATCH: profile may be open or invalid'}")
    
        # Rebuild as a true face for the actual extrusion (avoid relying on thin solid)
        heart_face = (
            cq.Workplane("XY")
            .spline(pts)
            .close()
            .wire()
            .toPending()
            .extrude(thickness)  # actual extrusion into a solid
        )
    
        # --- Debug: Step 2 ---
        step2_shape = heart_face.val()
        bb2 = step2_shape.BoundingBox()
        print("[Step 2 - Heart extruded]")
        print(f"  BoundingBox (xlen, ylen, zlen): ({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f})")
        print(f"  Expected zlen: {thickness:.2f}")
        print(f"  Volume: {step2_shape.Volume():.2f} (expected > 0)")
        print(f"  Solids: {heart_face.solids().size()} (expected: 1)")
        print(f"  Planar faces: {heart_face.faces('%Plane').size()} (expected >= 2: top & bottom)")
        print(f"  PASS/MISMATCH: {'PASS' if abs(bb2.zlen - thickness) < 0.05 and heart_face.solids().size() == 1 else 'MISMATCH: extrusion thickness/solids count wrong'}")
    
        result = heart_face
    
        # -----------------------------
        # Final object verification
        # -----------------------------
        final_shape = result.val()
        bb = final_shape.BoundingBox()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert bb.xlen > 0 and bb.ylen > 0, f"Expected positive XY extents, got xlen={bb.xlen}, ylen={bb.ylen}"
        assert abs(bb.zlen - thickness) < 0.05, f"Expected thickness {thickness}, got zlen={bb.zlen}"
        assert final_shape.Volume() > 0, f"Expected positive volume, got {final_shape.Volume()}"
        assert result.faces("%Plane").size() >= 2, f"Expected at least 2 planar faces (top/bottom), got {result.faces('%Plane').size()}"
    
        # Quick sanity: center should be near Z mid-plane (since extruded from XY in +Z, bbox zmin near 0)
        assert abs(bb.zmin - 0.0) < 0.1, f"Expected extrusion to start near Z=0, got zmin={bb.zmin}"
        assert abs(bb.zmax - thickness) < 0.1, f"Expected extrusion to end near Z={thickness}, got zmax={bb.zmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00857821/gpt_generated.stl')
