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
        base = 0.037173
        height = 0.759401
        thickness = 0.015931
    
        # Hollow wall thickness (not specified in prompt). Keep small but robust.
        wall = base * 0.25
    
        # Outer right triangle vertices (right angle at origin)
        pts = [(0.0, 0.0), (base, 0.0), (0.0, height)]
    
        # Build outer wire (closed)
        outer_wire = cq.Workplane("XY").polyline(pts).close().wire().val()
    
        # Offset inward to form inner wire
        # Use "intersection" for sharp corners on offset.
        inner_wire = outer_wire.offset2D(-wall, kind="intersection")
    
        # Create a face with a triangular hole
        face = cq.Face.makeFromWires(outer_wire, [inner_wire])
    
        # Extrude the face into a 3D solid
        result = cq.Workplane("XY").add(face).extrude(thickness)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00980412/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00980412/gpt_generated.step')
