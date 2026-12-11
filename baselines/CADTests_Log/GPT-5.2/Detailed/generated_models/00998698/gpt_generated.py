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
        # Parameters (units as given)
        rect_x = 0.5
        rect_y = 0.433013
        tri_leg = (rect_x - rect_y) / 2.0  # small clipped corners
        plate_thk = 0.125
    
        hex_d = 0.5          # interpret as CadQuery polygon "diameter" (circumscribed circle diameter)
        hex_extrude = 0.75
    
        # Place hex centers along X at opposite ends, aligned with ends.
        # Use circumradius = diameter/2
        hex_r_circ = hex_d / 2.0
        # Move centers close to the plate ends, with tiny inset to ensure intersection with plate.
        x_center = rect_x / 2.0 - 1e-3
    
        # --- Step 1a: Base plate rectangle extruded ---
        plate = cq.Workplane("XY").rect(rect_x, rect_y).extrude(plate_thk)
    
        bb = plate.val().BoundingBox()
        print(f"[Step 1a - Plate pre-cuts] BB (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected ({rect_x:.6f},{rect_y:.6f},{plate_thk:.6f})")
        print(f"[Step 1a - Plate pre-cuts] Volume={plate.val().Volume():.6f} expected ~{rect_x*rect_y*plate_thk:.6f}")
        print(f"[Step 1a - Plate pre-cuts] Faces={plate.faces().size()} (expected 6)")
        print(f"[Step 1a - Plate pre-cuts] {'PASS' if abs(bb.xlen-rect_x)<1e-6 and abs(bb.ylen-rect_y)<1e-6 and abs(bb.zlen-plate_thk)<1e-6 else 'MISMATCH: plate dims'}")
    
        # --- Step 1b: Cut 4 triangular prisms to make octagonal top outline ---
        hx, hy = rect_x / 2.0, rect_y / 2.0
    
        def tri_wire(cx, cy, sx, sy, leg):
            return (
                cq.Workplane("XY")
                .polyline([
                    (cx, cy),
                    (cx - sx * leg, cy),
                    (cx, cy - sy * leg),
                    (cx, cy),
                ])
                .close()
            )
    
        tris = [
            tri_wire(+hx, +hy, +1, +1, tri_leg),
            tri_wire(-hx, +hy, -1, +1, tri_leg),
            tri_wire(-hx, -hy, -1, -1, tri_leg),
            tri_wire(+hx, -hy, +1, -1, tri_leg),
        ]
    
        for tri in tris:
            plate = plate.cut(tri.extrude(plate_thk))
    
        bb = plate.val().BoundingBox()
        vol_plate = plate.val().Volume()
        expected_cut_vol = 4.0 * (0.5 * tri_leg * tri_leg) * plate_thk
        expected_plate_vol = rect_x * rect_y * plate_thk - expected_cut_vol
        print(f"[Step 1b - Octagonal plate] BB (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected approx ({rect_x:.6f},{rect_y:.6f},{plate_thk:.6f})")
        print(f"[Step 1b - Octagonal plate] Volume={vol_plate:.6f} expected ~{expected_plate_vol:.6f}")
        print(f"[Step 1b - Octagonal plate] Faces={plate.faces().size()} Planar={plate.faces('%Plane').size()}")
        print(f"[Step 1b - Octagonal plate] {'PASS' if abs(bb.xlen-rect_x)<1e-6 and abs(bb.ylen-rect_y)<1e-6 and abs(bb.zlen-plate_thk)<1e-6 else 'MISMATCH: bbox changed unexpectedly'}")
    
        # --- Step 2: Build two hex columns as separate solids starting from top of plate ---
        # Workplane at top face, then extrude with combine=False to avoid boolean failures.
        top_wp = plate.faces(">Z").workplane(centerOption="CenterOfMass")
    
        cols = (
            top_wp
            .pushPoints([(-x_center, 0.0), (x_center, 0.0)])
            .polygon(6, hex_d)
            .extrude(hex_extrude, combine=False)
        )
    
        # Debug: columns as separate solids
        # cols may contain two solids on stack; use solids().size()
        print(f"[Step 2 - Hex columns raw] Stack size={cols.size()} Solids on selection={cols.solids().size()} (expected 2)")
        if cols.solids().size() >= 1:
            # Make a compound bbox by unioning via add, for inspection, or just bbox of first solid
            s0 = cols.solids().vals()[0]
            bb0 = s0.BoundingBox()
            print(f"[Step 2 - Hex columns raw] First column BB (x,y,z)=({bb0.xlen:.6f},{bb0.ylen:.6f},{bb0.zlen:.6f}) expected z={hex_extrude:.6f}")
        print(f"[Step 2 - Hex columns raw] {'PASS' if cols.solids().size()==2 else 'MISMATCH: expected 2 column solids'}")
    
        # --- Step 3: Union plate + columns ---
        # Convert cols into a single object by unioning both columns together, then union with plate.
        col_shapes = cols.solids().vals()
        col_union = cq.Workplane("XY").add(col_shapes[0])
        if len(col_shapes) > 1:
            for s in col_shapes[1:]:
                col_union = col_union.union(cq.Workplane("XY").add(s))
    
        result = plate.union(col_union)
    
        # --- Debug: Step 3 (final) ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol_final = solid.Volume()
        expected_final_vol = expected_plate_vol + 2.0 * ((3.0 * math.sqrt(3.0) / 2.0) * (hex_r_circ ** 2)) * hex_extrude
        print(f"[Step 3 - Final] BB (x,y,z)=({bb.xlen:.6f},{bb.ylen:.6f},{bb.zlen:.6f}) expected z ~{plate_thk+hex_extrude:.6f}")
        print(f"[Step 3 - Final] Volume={vol_final:.6f} expected ~{expected_final_vol:.6f}")
        print(f"[Step 3 - Final] Faces={result.faces().size()} Planar={result.faces('%Plane').size()} Cyl={result.faces('%Cylinder').size()}")
        print(f"[Step 3 - Final] {'PASS' if abs(bb.zlen-(plate_thk+hex_extrude))<2e-3 else 'MISMATCH: overall height'}")
    
        # --- Final object verification ---
        # Expect overall Z height exact-ish
        TOL = 3e-3
        assert abs(bb.zlen - (plate_thk + hex_extrude)) < TOL, f"Overall Z: expected {plate_thk+hex_extrude}, got {bb.zlen}"
    
        # Plate XY extents must be at least original (columns may extend beyond Y, so only assert >=)
        assert bb.xlen >= rect_x - 1e-6, f"Overall X: expected >= {rect_x}, got {bb.xlen}"
        assert bb.ylen >= rect_y - 1e-6, f"Overall Y: expected >= {rect_y}, got {bb.ylen}"
    
        # Two columns should have created additional vertical planar faces; ensure there are many planar faces
        assert result.faces("%Plane").size() >= 12, f"Planar faces: expected >=12, got {result.faces('%Plane').size()}"
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume should be close (boolean intersection with plate may reduce slightly if overlap differs; allow tolerance)
        assert abs(vol_final - expected_final_vol) / expected_final_vol < 0.12, f"Volume: expected ~{expected_final_vol}, got {vol_final}"
    
        # Symmetry about Y and Z planes in X direction (columns placed symmetrically)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 2e-3, f"Center of mass X: expected ~0 (symmetric columns), got {com.x}"
        assert abs(com.y) < 2e-3, f"Center of mass Y: expected ~0, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998698/gpt_generated.stl')
