import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        rect_L = 60.0   # rectangle long side (X)
        rect_W = 30.0   # rectangle short side (Y)
    
        trap_top = rect_L        # smaller parallel edge equals rectangle larger edge
        trap_bot = 100.0         # longer parallel edge (trapezoid)
        trap_h = 20.0            # trapezoid height (in +Y from the attachment edge)
    
        extrude_H = 80.0         # "large amount" extrusion in +Z
    
        assert trap_bot > trap_top, "Trapezoid must have a longer base than the attached base"
        assert trap_top == rect_L, "Trapezoid smaller base must match rectangle larger side"
    
        # --- Step 1: Build a single 2D outline (rectangle + attached isosceles trapezoid) ---
        # Rectangle centered at origin:
        # bottom-left: (-rect_L/2, -rect_W/2)
        # top-left:    (-rect_L/2,  rect_W/2)
        # top-right:   ( rect_L/2,  rect_W/2)
        # bottom-right:( rect_L/2, -rect_W/2)
        #
        # Attach trapezoid's smaller base to rectangle's top edge at y = rect_W/2.
        # Trapezoid outer top vertices match rectangle top corners:
        # (-trap_top/2, rect_W/2) and (trap_top/2, rect_W/2)
        # Trapezoid bottom (long) base at y = rect_W/2 + trap_h:
        # (-trap_bot/2, rect_W/2 + trap_h) and (trap_bot/2, rect_W/2 + trap_h)
        xL = rect_L / 2.0
        yB = -rect_W / 2.0
        yT = rect_W / 2.0
    
        profile = (
            cq.Workplane("XY")
            .moveTo(-xL, yB)                       # rectangle bottom-left
            .lineTo(xL, yB)                        # bottom edge
            .lineTo(xL, yT)                        # right edge up to top-right (attachment point)
            .lineTo(trap_bot / 2.0, yT + trap_h)   # up/right along trapezoid side to long base right
            .lineTo(-trap_bot / 2.0, yT + trap_h)  # long base
            .lineTo(-xL, yT)                       # down/right trapezoid side to top-left (attachment point)
            .close()
        )
    
        # --- Step 2: Extrude the entire sketch by a large amount ---
        result = profile.extrude(extrude_H)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall dimensions:
        exp_x = trap_bot
        exp_y = rect_W + trap_h
        exp_z = extrude_H
    
        assert abs(bb.xlen - exp_x) < TOL, f"BoundingBox X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"BoundingBox Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"BoundingBox Z length: expected {exp_z}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"BoundingBox zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_H) < TOL, f"BoundingBox zmax: expected {extrude_H}, got {bb.zmax}"
    
        # Volume check: volume = (area of 2D profile) * extrude_H
        rect_area = rect_L * rect_W
        trap_area = (trap_top + trap_bot) * 0.5 * trap_h
        exp_vol = (rect_area + trap_area) * extrude_H
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 1e-3, (
            f"Volume: expected {exp_vol}, got {actual_vol}"
        )
    
        # Pure extrusion => all planar faces, no cylinders.
        plane_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
        assert plane_faces == result.faces().size(), (
            f"All faces planar: expected {result.faces().size()} planar, got {plane_faces}"
        )
    
        # One top and one bottom face
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Center-of-mass inside bounding box
        c = solid.Center()
        assert (bb.xmin - TOL) <= c.x <= (bb.xmax + TOL), f"Center x out of bounds: {c.x} not in [{bb.xmin},{bb.xmax}]"
        assert (bb.ymin - TOL) <= c.y <= (bb.ymax + TOL), f"Center y out of bounds: {c.y} not in [{bb.ymin},{bb.ymax}]"
        assert (bb.zmin - TOL) <= c.z <= (bb.zmax + TOL), f"Center z out of bounds: {c.z} not in [{bb.zmin},{bb.zmax}]"
    
        # Probe line through interior should intersect exactly top and bottom faces
        midZ = extrude_H / 2.0
        faces_hit = solid.facesIntersectedByLine((0, 0, midZ), (0, 0, 1))
        assert len(faces_hit) == 2, f"facesIntersectedByLine at (0,0,midZ): expected 2 faces, got {len(faces_hit)}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00681760/gpt_generated.stl')
