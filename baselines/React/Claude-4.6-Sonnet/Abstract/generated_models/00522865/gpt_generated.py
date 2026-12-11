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
        # Parameters
        base_length = 40.0
        base_width = 20.0
        base_height = 3.0  # "slightly extruded"
    
        # Hollow: half the size of original
        hollow_length = base_length / 2  # 20
        hollow_width = base_width / 2    # 10
    
        # Top rectangle: 3/4 size, 1/4 extrusion
        top_length = base_length * 3 / 4   # 30
        top_width = base_width * 3 / 4     # 15
        top_height = base_height / 4       # 0.75
    
        # Tiny rectangles
        tiny_length = 3.0
        tiny_width = 2.0
        tiny_height = 1.0
    
        # --- Step 1: Base rectangle extruded ---
        base = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # --- Step 2: Cut hollow in center of base ---
        base = base.faces(">Z").workplane().rect(hollow_length, hollow_width).cutBlind(-base_height)
    
        # --- Step 3: Top rectangle on top of base, centered ---
        # Top of base is at Z = base_height = 3.0
        top = (
            cq.Workplane("XY")
            .workplane(offset=base_height)
            .rect(top_length, top_width)
            .extrude(top_height)
        )
    
        # --- Step 4: Two tiny rectangles ---
        # Top rectangle center is at (0, 0), top surface at Z = base_height + top_height
        # First line of symmetry = vertical (X axis divides left/right)
        # Second line of symmetry = horizontal (Y axis divides top/bottom)
        # "On either side of first line of symmetry" = left and right of vertical center line
        # "Slightly below second line of symmetry" = slightly below horizontal center (y slightly negative)
    
        # Place tiny rects on top of the top plate
        tiny_z = base_height + top_height
        offset_x = top_length / 4   # offset from center along X
        offset_y = -top_width / 8   # slightly below horizontal center (negative Y)
    
        tiny_rects = (
            cq.Workplane("XY")
            .workplane(offset=tiny_z)
            .pushPoints([(-offset_x, offset_y), (offset_x, offset_y)])
            .rect(tiny_length, tiny_width)
            .extrude(tiny_height)
        )
    
        # --- Combine all parts ---
        result = base.union(top).union(tiny_rects)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00522865/gpt_generated.stl')
