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
        base_length = 1.10769
        base_width = 0.474725
        base_height = 0.18989
    
        cyl_diam = base_length / 2
        cyl_radius = cyl_diam / 2
        cyl_height = base_width
    
        connector_box_size = cyl_diam
        connector_box_height = cyl_height / 2
    
        inner_cyl_diam = 0.194358
        inner_cyl_radius = inner_cyl_diam / 2
        inner_box_size = inner_cyl_diam
    
        # 1. Base box (centered at origin)
        base = cq.Workplane("XY").box(base_length, base_width, base_height, centered=True)
    
        # 2. Cylinder on top, partially protruding
        # Let's have the cylinder's center offset in X so it protrudes from the base
        cyl_offset_x = (base_length/2) - (cyl_radius * 0.7)  # 0.7 to ensure partial protrusion
        cyl_center_z = base_height/2 + cyl_height/2
        cylinder = (
            cq.Workplane("XY")
            .center(cyl_offset_x, 0)
            .workplane(offset=cyl_center_z)
            .circle(cyl_radius)
            .extrude(cyl_height, both=False)
        )
    
        # 3. Connector box on top of cylinder, centered on cylinder
        connector_center_z = cyl_center_z + cyl_height/2 + connector_box_height/2
        connector = (
            cq.Workplane("XY")
            .center(cyl_offset_x, 0)
            .workplane(offset=connector_center_z)
            .box(connector_box_size, connector_box_size, connector_box_height, centered=True)
        )
    
        # 4. Subtract inner cylinder and inner box
        # Inner cylinder: centered on cylinder axis, goes through all heights
        inner_cyl = (
            cq.Workplane("XY")
            .center(cyl_offset_x, 0)
            .workplane(offset=base_height/2)
            .circle(inner_cyl_radius)
            .extrude(base_height + cyl_height + connector_box_height, both=True)
        )
        # Inner box: same center, same width/length as inner cylinder, tall enough to cut through cylinder+connector
        inner_box_height = base_height + cyl_height + connector_box_height
        inner_box = (
            cq.Workplane("XY")
            .center(cyl_offset_x, 0)
            .workplane(offset=base_height/2)
            .box(inner_box_size, inner_box_size, inner_box_height, centered=True)
        )
    
        # 5. Arm: polyline, extruded along width of base
        # Polyline points (XY), Z=0, extrude along Y (width)
        arm_points = [
            (0, 0.316484),
            (-0.056, 0.483119),
            (base_length/2, 0.613244),
            (base_length/2, 0.434708)
        ]
        # Close the polyline
        arm_wire = (
            cq.Workplane("XY")
            .polyline(arm_points)
            .close()
        )
        arm = arm_wire.extrude(base_width, both=False)
    
        # 6. Combine all: base + cylinder + connector + arm, subtract inner_cyl and inner_box
        part = (
            base
            .union(cylinder)
            .union(connector)
            .union(arm)
            .cut(inner_cyl)
            .cut(inner_box)
        )
    
        # 7. Rotate and translate as required (example: rotate 20 deg about Y, move up so base bottom at Z=0)
        # Let's rotate 20 deg about Y, then move so base bottom is at Z=0
        min_z = -base_height/2
        part = (
            part
            .rotate((0,0,0), (0,1,0), 20)
            .translate((0, 0, -min_z))
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520638/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520638/gpt_generated.step')
