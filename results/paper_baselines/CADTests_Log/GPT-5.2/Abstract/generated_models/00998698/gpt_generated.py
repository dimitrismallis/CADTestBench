import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 160.0          # base rectangle length (X)
        W = 80.0           # base rectangle width (Y)
        corner_cut = 12.0  # right-triangle leg length removed at each corner
        plate_thk = 6.0    # small extrusion thickness for the surface
    
        # Hex legs/columns
        leg_height = 70.0
        # Align with ends and match plate width: use circumscribed diameter = plate width
        hex_diam = W
        hex_R = hex_diam / 2.0  # circumradius
        # Place centers so the hex's max X equals the plate end (no overhang)
        hex_center_x = (L / 2.0) - hex_R
    
        TOL = 1e-2
    
        # -------------------------------------------------------------------------
        # Step 1: Octagonal surface from rectangle with 4 corner right-triangle cutouts
        # -------------------------------------------------------------------------
        corners = [
            (( L/2,  W/2), ( L/2 - corner_cut,  W/2), ( L/2,  W/2 - corner_cut)),  # +X +Y
            ((-L/2,  W/2), (-L/2 + corner_cut,  W/2), (-L/2,  W/2 - corner_cut)),  # -X +Y
            ((-L/2, -W/2), (-L/2 + corner_cut, -W/2), (-L/2, -W/2 + corner_cut)),  # -X -Y
            (( L/2, -W/2), ( L/2 - corner_cut, -W/2), ( L/2, -W/2 + corner_cut)),  # +X -Y
        ]
    
        # Thin base to perform robust boolean cuts (acts as "sketch carrier")
        base2d = cq.Workplane("XY").rect(L, W).extrude(0.1)
    
        for p0, p1, p2 in corners:
            tri_solid = (
                cq.Workplane("XY")
                .moveTo(p0[0], p0[1])
                .lineTo(p1[0], p1[1])
                .lineTo(p2[0], p2[1])
                .close()
                .extrude(0.2)  # ensure full intersection through the thin base
            )
            base2d = base2d.cut(tri_solid)
    
        # --- Debug: Step 1 ---
        bb1 = base2d.val().BoundingBox()
        vol1 = base2d.val().Volume()
        expected_area = L * W - 4.0 * (corner_cut * corner_cut / 2.0)
        expected_vol1 = expected_area * 0.1
        print(f"[Step 1 - Octagonal surface (thin)] BB: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected x~{L:.2f}, y~{W:.2f}, z~0.10)")
        print(f"[Step 1 - Octagonal surface (thin)] Volume: {vol1:.2f} (expected ~{expected_vol1:.2f})")
        print(f"[Step 1 - Octagonal surface (thin)] Faces: {base2d.faces().size()}  Edges: {base2d.edges().size()}")
        print(f"[Step 1 - Octagonal surface (thin)] PASS={abs(bb1.xlen-L)<0.2 and abs(bb1.ylen-W)<0.2 and abs(bb1.zlen-0.1)<0.02}")
    
        # -------------------------------------------------------------------------
        # Step 2: Extrude octagonal surface to plate_thk
        # -------------------------------------------------------------------------
        plate = (
            base2d.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .add(base2d.faces(">Z").val())
            .toPending()
            .extrude(plate_thk - 0.1)
        )
    
        # --- Debug: Step 2 ---
        bb2 = plate.val().BoundingBox()
        vol2 = plate.val().Volume()
        expected_vol2 = expected_area * plate_thk
        print(f"[Step 2 - Plate extruded] BB: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected x~{L:.2f}, y~{W:.2f}, z~{plate_thk:.2f})")
        print(f"[Step 2 - Plate extruded] Volume: {vol2:.2f} (expected ~{expected_vol2:.2f})")
        print(f"[Step 2 - Plate extruded] Planar faces: {plate.faces('%Plane').size()} (expect >= 2)")
        print(f"[Step 2 - Plate extruded] PASS={abs(bb2.zlen-plate_thk)<0.05 and abs(vol2-expected_vol2)/expected_vol2 < 0.03}")
    
        # -------------------------------------------------------------------------
        # Step 3: Two regular hexagons on top face, symmetric at opposite X ends
        # -------------------------------------------------------------------------
        legs_profile = (
            plate.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints([( hex_center_x, 0.0), (-hex_center_x, 0.0)])
            .polygon(6, hex_diam)
        )
    
        # --- Debug: Step 3 ---
        bb3 = plate.val().BoundingBox()
        print(f"[Step 3 - Hex profiles pending] Base BB unchanged: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Hex profiles pending] Workplane stack size (profiles): {legs_profile.size()} (expect > 0)")
        print(f"[Step 3 - Hex profiles pending] Hex center X used: {hex_center_x:.2f} (expected {L/2-hex_R:.2f}); Hex R={hex_R:.2f}")
        print(f"[Step 3 - Hex profiles pending] PASS={legs_profile.size() > 0 and abs(hex_center_x-(L/2-hex_R))<1e-6}")
    
        # -------------------------------------------------------------------------
        # Step 4: Extrude hexagons upward to form two hexagonal columns
        # -------------------------------------------------------------------------
        result = legs_profile.extrude(leg_height)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        expected_hex_area = (3.0 * math.sqrt(3) / 2.0) * (hex_R ** 2)
        expected_total_vol = expected_vol2 + 2.0 * expected_hex_area * leg_height
        print(f"[Step 4 - Hex legs extruded] BB: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f} (expected x~{L:.2f}, y~{W:.2f}, z~{plate_thk+leg_height:.2f})")
        print(f"[Step 4 - Hex legs extruded] Volume: {vol4:.2f} (expected ~{expected_total_vol:.2f})")
        print(f"[Step 4 - Hex legs extruded] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 4 - Hex legs extruded] Cylinder faces: {result.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 4 - Hex legs extruded] PASS={abs(bb4.xlen-L)<0.25 and abs(bb4.zlen-(plate_thk+leg_height))<0.1 and result.solids().size()==1}")
    
        # -------------------------------------------------------------------------
        # --- Final object verification ---
        # -------------------------------------------------------------------------
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions (legs should not exceed plate extents in X/Y due to sizing/placement)
        assert abs(bb.xlen - L) < 0.25, f"Overall X length: expected ~{L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 0.25, f"Overall Y width: expected ~{W}, got {bb.ylen}"
        assert abs(bb.zlen - (plate_thk + leg_height)) < 0.25, (
            f"Overall Z height: expected ~{plate_thk+leg_height}, got {bb.zlen}"
        )
    
        # Centering and Z-min
        assert abs((bb.xmin + bb.xmax) / 2.0) < 0.1, f"X centered: expected ~0, got {(bb.xmin+bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < 0.1, f"Y centered: expected ~0, got {(bb.ymin+bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < 0.25, f"Z min: expected ~0, got {bb.zmin}"
    
        # Volume check (sum of plate + two prisms)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 0.05, f"Volume: expected ~{expected_total_vol:.2f}, got {actual_vol:.2f}, rel_err={rel_err:.3f}"
    
        # Topology sanity
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Expect at least 12 vertical planar faces from two hex columns (6 each)
        vertical_planar = result.faces("%Plane").faces("#Z")
        assert vertical_planar.size() >= 12, f"Vertical planar faces: expected >=12 (from 2 hexes), got {vertical_planar.size()}"
    
        # Symmetry sanity: COM should lie on X=0 and Y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.2, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 0.2, f"Center of mass Y: expected ~0, got {com.y}"
    
        # Verify hex columns reach both X ends (within tolerance)
        assert abs(bb.xmax - (L/2.0)) < 0.25, f"X max: expected ~{L/2.0}, got {bb.xmax}"
        assert abs(bb.xmin - (-L/2.0)) < 0.25, f"X min: expected ~{-L/2.0}, got {bb.xmin}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00998698/gpt_generated.stl')
