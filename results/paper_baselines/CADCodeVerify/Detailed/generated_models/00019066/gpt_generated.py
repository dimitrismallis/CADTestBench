import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    base_length = 0.345
    base_width = 0.0024
    base_thickness = 0.001  # thin main body

    rod_x = 0.00375
    rod_y = 0.0075
    rod_height = 3 * base_length  # rod height is 3x the main rectangle length

    # Create main thin rectangular block
    base = (
        cq.Workplane("XY")
        .box(base_length, base_width, base_thickness, centered=(True, True, False))
    )

    # Place the rod at the bottom left corner of the base, perpendicular (upwards)
    rod_origin_x = -base_length/2 + rod_x/2
    rod_origin_y = -base_width/2 + rod_y/2
    rod_origin_z = base_thickness  # on top of the base

    rod = (
        cq.Workplane("XY")
        .transformed(offset=(rod_origin_x, rod_origin_y, rod_origin_z))
        .box(rod_x, rod_y, rod_height, centered=(True, True, False))
    )

    # Combine base and rod
    result = base.union(rod)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00019066/gpt_generated.stl')