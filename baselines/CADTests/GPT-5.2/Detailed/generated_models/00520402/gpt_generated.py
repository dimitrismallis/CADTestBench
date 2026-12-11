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
        # --- Parameters (units as-given) ---
        h0 = 0.75
        od = 0.078575
        id_ = 0.058318
    
        # Interpret "extrude it along its length" as increasing tube length in +Z
        extra_len = 1.50
        H = h0 + extra_len
    
        # Semi-circular cut diameter
        cut_d = 0.078654
        cut_r = cut_d / 2.0
    
        # --- Step 1: Hollow cylinder (tube) ---
        tube = (
            cq.Workplane("XY")
            .circle(od / 2.0)
            .extrude(H)
            .faces(">Z").workplane()
            .circle(id_ / 2.0)
            .cutThruAll()
        )
    
        # --- Step 2: Semicylindrical notch tool from half-disk profile extruded along X ---
        # Half-disk in YZ plane with the curved edge at +Z in that plane (local 2D coords are (Y,Z)).
        tool_len = od * 3.0  # long enough to span across tube
    
        halfdisk = (
            cq.Workplane("YZ")
            .moveTo(-cut_r, 0)
            .threePointArc((0, cut_r), (cut_r, 0))
            .lineTo(-cut_r, 0)
            .close()
        )
    
        notch_tool = halfdisk.extrude(tool_len)  # extrude along +X from the YZ plane
    
        # Center tool about X=0, rotate about global Z, then position at mid-height
        rot_deg = 90.0
        notch_tool = (
            notch_tool
            .translate((-tool_len / 2.0, 0, 0))
            .rotate((0, 0, 0), (0, 0, 1), rot_deg)
            .translate((0, 0, H / 2.0))
        )
    
        # --- Step 3: Cut the notch from the tube ---
        result = tube.cut(notch_tool)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents (tube built from z=0 to z=H)
        assert abs(bb.zlen - H) < TOL, f"BB Z length: expected {H}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"BB zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"BB zmax: expected {H}, got {bb.zmax}"
    
        # Cut should not increase OD envelope in X/Y (allow small tolerance)
        assert bb.xlen <= od + 5e-4, f"BB X length: expected <= {od}, got {bb.xlen}"
        assert bb.ylen <= od + 5e-4, f"BB Y length: expected <= {od}, got {bb.ylen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # OD + ID cylinders should exist
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >= 2 (OD+ID), got {cyl_faces}"
    
        # Bore void exists at axis
        midz = H / 2.0
        assert solid.isInside((0, 0, midz), tolerance=1e-8) is False, (
            "Inner bore presence: expected center axis point hollow (not inside solid), "
            f"but isInside returned True at (0,0,{midz})"
        )
    
        # Wall material exists
        Ro = od / 2.0
        Ri = id_ / 2.0
        wall_r = (Ro + Ri) / 2.0
        assert solid.isInside((0, wall_r, midz), tolerance=1e-8) is True, (
            "Tube wall: expected a point in wall thickness to be inside solid, "
            f"but isInside returned False at (0,{wall_r},{midz})"
        )
    
        # Volume sanity relative to base tube volume
        base_vol = math.pi * (Ro**2 - Ri**2) * H
        final_vol = solid.Volume()
        assert final_vol < base_vol, f"Volume: expected final < base {base_vol}, got {final_vol}"
        assert final_vol > 0.4 * base_vol, f"Volume: expected > {0.4*base_vol}, got {final_vol}"
    
        # Notch presence: at least one cardinal near-OD point at mid-height should be removed
        probe_r = Ro * 0.98
        probes = [
            ( probe_r, 0, midz),
            (-probe_r, 0, midz),
            (0,  probe_r, midz),
            (0, -probe_r, midz),
        ]
        inside_flags = [solid.isInside(p, tolerance=1e-8) for p in probes]
        assert any(flag is False for flag in inside_flags), (
            "Notch presence: expected at least one cardinal near-OD point at mid-height to be removed. "
            f"inside_flags={inside_flags} probes={probes}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520402/gpt_generated.stl')
