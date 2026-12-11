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
        # --- Parameters ---
        plate_side = 40.0
        plate_thk = 3.0
    
        hole_d = 2.0
        corner_margin = 4.0  # distance from each edge to hole center
    
        tube_od = 16.0
        tube_id = 12.0
        tube_h = 14.0  # taller than plate so it "extends through" it
    
        # --- Step 1: Square plate, slightly extruded ---
        result = cq.Workplane("XY").box(plate_side, plate_side, plate_thk, centered=True)
    
        # --- Step 2: Four tiny circular through-holes near the corners ---
        hole_rect = plate_side - 2.0 * corner_margin
        result = (
            result
            .faces(">Z").workplane()
            .rect(hole_rect, hole_rect, forConstruction=True)
            .vertices()
            .circle(hole_d / 2.0)
            .cutThruAll()
        )
    
        # --- Step 3: Hollow cylinder (tube) intersecting the plate center, extending through it ---
        # Build tube from z=0..tube_h then translate to center at z=0.
        tube = (
            cq.Workplane("XY")
            .circle(tube_od / 2.0)
            .circle(tube_id / 2.0)
            .extrude(tube_h)
            .translate((0, 0, -tube_h / 2.0))
        )
    
        result = result.union(tube)
    
        # --- Final object verification ---
        TOL = 0.05
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: tube is within plate in XY (OD=16 < 40) so XY should be plate side, Z should be tube height.
        assert abs(bb.xlen - plate_side) < TOL, f"BB X: expected {plate_side}, got {bb.xlen}"
        assert abs(bb.ylen - plate_side) < TOL, f"BB Y: expected {plate_side}, got {bb.ylen}"
        assert abs(bb.zlen - tube_h) < TOL, f"BB Z: expected {tube_h}, got {bb.zlen}"
    
        # Centering / symmetry: should be centered on origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected ~(0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Cylindrical faces:
        # Boolean union splits the tube's inner/outer cylinders into multiple faces (above/within/below plate),
        # so the exact count is not stable. But it must be at least:
        # - 4 from the corner holes
        # - 2+ from the tube (inner and outer, possibly split)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces >= 6, f"Cylindrical faces: expected at least 6, got {cyl_faces}"
    
        # Ensure we have at least 4 cylindrical faces corresponding to the 4 small holes (they should not be split).
        # These are the smallest-radius cylinders; instead of radius-based queries (not allowed), ensure we at least
        # still have multiple cylinder faces beyond the tube ones: cyl_faces should be >= 6 already checked.
        # Add a sanity check that it's not unreasonably high for this simple model.
        assert cyl_faces <= 20, f"Cylindrical faces: expected <= 20 for this model, got {cyl_faces}"
    
        # Planar faces: count can vary with boolean splits; check a sensible minimum.
        plane_faces = result.faces("%PLANE").size()
        assert plane_faces >= 8, f"Planar faces: expected at least 8, got {plane_faces}"
    
        # Volume check: union of (plate - 4 holes) with tube, subtracting overlap where tube passes through plate thickness
        plate_vol = plate_side * plate_side * plate_thk
        holes_vol = 4.0 * math.pi * (hole_d / 2.0) ** 2 * plate_thk
        plate_net = plate_vol - holes_vol
    
        tube_area = math.pi * ((tube_od / 2.0) ** 2 - (tube_id / 2.0) ** 2)
        tube_vol = tube_area * tube_h
        overlap_vol = tube_area * plate_thk  # tube spans full plate thickness at the center
    
        expected_vol = plate_net + tube_vol - overlap_vol
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, (
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3%})"
        )
    
        # Ensure tube is hollow: point on axis should be outside solid (in the void)
        assert not solid.isInside((0, 0, tube_h * 0.25), tolerance=1e-6), (
            "Tube ID void: expected point on axis to be outside solid (hollow), but it is inside."
        )
    
        # Ensure tube wall exists: point between ID and OD should be inside solid
        assert solid.isInside((tube_id / 2.0 + 0.5, 0, 0), tolerance=1e-6), (
            "Tube wall: expected point in tube wall to be inside solid, but it is outside."
        )
    
        # Ensure one of the corner-hole centers is actually a void through the plate:
        # pick the +X,+Y hole center at z=0 (plate mid-plane).
        hole_xy = (plate_side / 2.0 - corner_margin, plate_side / 2.0 - corner_margin)
        assert not solid.isInside((hole_xy[0], hole_xy[1], 0), tolerance=1e-6), (
            f"Corner hole void: expected point at ({hole_xy[0]:.2f},{hole_xy[1]:.2f},0) to be outside solid, but it is inside."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00983173/gpt_generated.stl')
