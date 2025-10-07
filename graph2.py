from PIL import Image, ImageDraw
import math
import json
from colormath.color_objects import sRGBColor, LabColor
from colormath.color_conversions import convert_color
from math import sqrt

full_dmc_color_list = []

color_amount = int(input("Количество цветов: "))
number_of_stitches = int(input("Количество крестиков по ширине: "))

def create_legend(else_else_one_list):
    square_size = 50
    padding = 10

    rows = len(else_else_one_list)
    img_width = (square_size + padding) + padding*12
    img_height = rows * (square_size + 4 * padding)
    img = Image.new('RGB', (img_width, img_height), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    for i, color in enumerate(else_else_one_list):
        y = (i * (square_size + 4 * padding))
        draw.rectangle([padding, y, padding + square_size, y + square_size], fill=color['rgb'])
        text = f"{color['floss']} - {color['name']}"
        draw.text((padding - 10, y + square_size + padding), text, fill=(0, 0, 0))

    img.save('dmc_colors.png')


def lab_distance(lab1, lab2):
    return sqrt((lab1.lab_l - lab2.lab_l) ** 2 + (lab1.lab_a - lab2.lab_a) ** 2 + (lab1.lab_b - lab2.lab_b) ** 2)

with open('rgb-dmc.json', 'r') as f:
    dmc_colors_raw = json.load(f)

dmc_colors_lab = []
for c in dmc_colors_raw:
    rgb = sRGBColor(c['r'], c['g'], c['b'], is_upscaled=True)
    lab = convert_color(rgb, LabColor)
    dmc_colors_lab.append({
        'floss': c['floss'],
        'name': c['description'],
        'lab': lab,
        'rgb': (c['r'], c['g'], c['b'])})

def find_closest_dmc(rgb):
    lab_color = convert_color(sRGBColor(*rgb, is_upscaled=True), LabColor)
    min_dist = float('inf')
    closest = None
    for dmc in dmc_colors_lab:
        dist = lab_distance(lab_color, dmc['lab'])
        if dist < min_dist:
            min_dist = dist
            closest = dmc
    return closest

with Image.open("images2.png") as img:
    scale_factor = float(img.width) / number_of_stitches
    new_height = math.ceil(img.height / scale_factor)
    img_small = img.resize((number_of_stitches, new_height))
    img_small = img_small.quantize(colors=color_amount)
    img_small = img_small.convert("RGB")
    dmc_img = Image.new("RGB", img_small.size)
    pixels = dmc_img.load()
    for y in range(img_small.height):
        for x in range(img_small.width):
            rgb = img_small.getpixel((x, y))
            closest_dmc = find_closest_dmc(rgb)
            pixels[x, y] = closest_dmc['rgb']
            full_dmc_color_list.append(closest_dmc['name'])

    dmc_img_scaled = dmc_img.resize((dmc_img.width * 25, dmc_img.height * 25), resample=Image.NEAREST)

    draw = ImageDraw.Draw(dmc_img_scaled)
    for width_coord in range(1, number_of_stitches):
        width_position = width_coord * 25
        draw.line([(width_position, 0), (width_position, dmc_img_scaled.height)], fill=(0, 0, 0), width=1)
    for height_coord in range(new_height):
        height_position = height_coord * 25
        draw.line([(0, height_position), (dmc_img_scaled.width, height_position)], fill=(0, 0, 0), width=1)

    unique_dmc_color_list = list(set(full_dmc_color_list))
    list_of_colors_for_legend = []
    
    for dmc_color in unique_dmc_color_list:
        result = next((d for d in dmc_colors_lab if d.get("name") == dmc_color), None)
        list_of_colors_for_legend.append(result)

    create_legend(list_of_colors_for_legend)
    dmc_img_scaled.save('dmc_image.png')