import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def _pick_main_wire(offset_result):
        """offset2D may return a Wire or a list of Wires; pick the most relevant one."""
        if isinstance(offset_result, list):
            # choose the wire with the largest length
            return max(offset_result, key=lambda w: w.Length())
        return offset_result
    
    def create_cad() -> cq.Workplane:
        horiz_len = 0.024896
        curve_rise = 0.752339
        extra_straight = 0.12
        strip_width = 0.02
        extrude_depth = 0.018672
    
        p0 = cq.Vector(0, 0, 0)
        p1 = cq.Vector(horiz_len, 0, 0)
        p2 = cq.Vector(horiz_len, curve_rise, 0)
        p3 = cq.Vector(horiz_len, curve_rise + extra_straight, 0)
    
        c1 = cq.Vector(horiz_len + 0.018, 0.28 * curve_rise, 0)
        c2 = cq.Vector(horiz_len + 0.010, 0.65 * curve_rise, 0)
    
        e_h = cq.Edge.makeLine(p0, p1)
        e_s = cq.Edge.makeSpline([p1, c1, c2, p2])
        e_v = cq.Edge.makeLine(p2, p3)
    
        spine = cq.Wire.assembleEdges([e_h, e_s, e_v])
    
        outer = _pick_main_wire(spine.offset2D(strip_width / 2.0, kind="arc"))
        inner = _pick_main_wire(spine.offset2D(-strip_width / 2.0, kind="arc"))
    
        o_edges = list(outer.Edges())
        i_edges = list(inner.Edges())
    
        o0 = o_edges[0].startPoint()
        o1 = o_edges[-1].endPoint()
        i0 = i_edges[0].startPoint()
        i1 = i_edges[-1].endPoint()
    
        c_end = cq.Edge.makeLine(o1, i1)
        c_start = cq.Edge.makeLine(i0, o0)
    
        boundary = cq.Wire.assembleEdges(o_edges + [c_end] + list(reversed(i_edges)) + [c_start])
    
        face = cq.Face.makeFromWires(boundary)
        solid = cq.Solid.extrudeLinear(face, cq.Vector(0, 0, 0), cq.Vector(0, 0, extrude_depth))
    
        return cq.Workplane("XY").newObject([solid])
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00995733/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00995733/gpt_generated.step')
