import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # -------------------------
        # Parameters (mm)
        # -------------------------
        door_Lx = 100.0
        door_Wy = 60.0
        door_tz = 6.0
    
        hinge_Ly = door_Wy / 2.0
        hinge_Wz = door_tz / 2.0
        hinge_tx = 11.0  # ~2x door_tz
    
        # -------------------------
        # Step 1: Door plate (in XY), thickness in +Z, bottom at z=0
        # -------------------------
        door_wp = (
            cq.Workplane("XY")
            .box(door_Lx, door_Wy, door_tz, centered=True)
            .translate((0, 0, door_tz / 2.0))
        )
        door_solid = door_wp.val()
    
        # -------------------------
        # Step 2: Hinge plate (in YZ conceptually), implemented as an explicit box
        # Inner face on YZ plane x=0, centered in Y, centered at z=door_tz/2.
        # -------------------------
        hinge_wp = (
            cq.Workplane("XY")
            .box(hinge_tx, hinge_Ly, hinge_Wz, centered=True)
            .translate((hinge_tx / 2.0, 0, door_tz / 2.0))
        )
        hinge_solid = hinge_wp.val()
    
        # -------------------------
        # Step 3: Robust union (avoid Workplane parent-context ambiguity)
        # -------------------------
        result = cq.Workplane("XY").add(door_solid).union(hinge_solid)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_xmin = -door_Lx / 2.0
        expected_xmax = door_Lx / 2.0 + hinge_tx
        expected_ymin = -door_Wy / 2.0
        expected_ymax = door_Wy / 2.0
        expected_zmin = 0.0
        expected_zmax = door_tz
    
        assert abs(bb.xmin - expected_xmin) < TOL, f"Xmin: expected {expected_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - expected_xmax) < TOL, f"Xmax: expected {expected_xmax}, got {bb.xmax}"
        assert abs(bb.ymin - expected_ymin) < TOL, f"Ymin: expected {expected_ymin}, got {bb.ymin}"
        assert abs(bb.ymax - expected_ymax) < TOL, f"Ymax: expected {expected_ymax}, got {bb.ymax}"
        assert abs(bb.zmin - expected_zmin) < TOL, f"Zmin: expected {expected_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - expected_zmax) < TOL, f"Zmax: expected {expected_zmax}, got {bb.zmax}"
    
        expected_xlen = expected_xmax - expected_xmin
        expected_ylen = expected_ymax - expected_ymin
        expected_zlen = expected_zmax - expected_zmin
        assert abs(bb.xlen - expected_xlen) < TOL, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < TOL, f"Overall Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Overall Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Volume with overlap for x in [0, door_Lx/2]
        V_door = door_Lx * door_Wy * door_tz
        V_hinge = hinge_tx * hinge_Ly * hinge_Wz
        V_overlap = (door_Lx / 2.0) * hinge_Ly * hinge_Wz
        V_expected = V_door + V_hinge - V_overlap
        V_actual = solid.Volume()
        assert abs(V_actual - V_expected) / V_expected < 0.01, (
            f"Volume: expected {V_expected:.3f}, got {V_actual:.3f}"
        )
    
        # Single solid, planar faces only
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        total_faces = result.faces().size()
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == total_faces, f"Planar faces: expected all planar ({total_faces}), got {plane_faces} planar"
        assert total_faces > 6, f"Face count: expected > 6, got {total_faces}"
    
        # Face on x=0 (hinge inner face region) and face on z=0 (door bottom)
        yz_faces_at_x0 = [
            f for f in result.faces("%Plane").vals()
            if abs(f.BoundingBox().xmin - 0.0) < TOL and abs(f.BoundingBox().xmax - 0.0) < TOL
        ]
        assert len(yz_faces_at_x0) >= 1, f"Planar faces at x=0: expected >=1, got {len(yz_faces_at_x0)}"
    
        xy_faces_at_z0 = [
            f for f in result.faces("%Plane").vals()
            if abs(f.BoundingBox().zmin - 0.0) < TOL and abs(f.BoundingBox().zmax - 0.0) < TOL
        ]
        assert len(xy_faces_at_z0) >= 1, f"Planar faces at z=0: expected >=1, got {len(xy_faces_at_z0)}"
    
        # Relationship checks
        ratio = hinge_tx / door_tz
        assert 1.7 < ratio < 2.1, f"Hinge/door thickness ratio: expected ~2, got {ratio}"
    
        # Centering in Y by symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected ~0, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00524912/gpt_generated.stl')
