from flask import Flask, request, render_template
from PIL import Image
from collections import defaultdict

app = Flask(__name__)

# RGB 문자열 → 튜플 변환
def parse_rgb(rgb_str):
    return tuple(map(int, rgb_str.replace(" ", "").split(',')))

# 가장 가까운 색 찾기
def get_similar_color(pixel, mapping):
    min_distance = float('inf')
    closest_name = None

    for rgb, name in mapping.items():
        distance = sum((pixel[i] - rgb[i])**2 for i in range(3))
        if distance < min_distance:
            min_distance = distance
            closest_name = name

    return closest_name

# 메인 페이지
@app.route('/')
def index():
    return render_template('index.html')

# 업로드 처리
@app.route('/upload', methods=['POST'])
def upload_image():
    rgb_codes = request.form.getlist('rgb_codes')
    color_names = request.form.getlist('color_names')

    # 색상 매핑
    color_mapping = {
        parse_rgb(rgb_codes[i]): color_names[i]
        for i in range(len(rgb_codes))
        if rgb_codes[i] and color_names[i]
    }

    image_file = request.files['image']
    image = Image.open(image_file).convert('RGB')
    width, height = image.size
    pixels = image.load()

    column_color_counts = [defaultdict(int) for _ in range(width)]
    total_color_counts = defaultdict(int)

    # 픽셀 분석
    for x in range(width):
        for y in range(height):
            color = pixels[x, y]
            name = get_similar_color(color, color_mapping)

            if name:
                column_color_counts[x][name] += 1
                total_color_counts[name] += 1

    # 🔥 전체 색상 리스트
    total_result = []
    for color, count in total_color_counts.items():
        rgb = next(k for k, v in color_mapping.items() if v == color)
        total_result.append((color, count, rgb))

    # 🔥 열별 리스트
    column_result = []
    for col in column_color_counts:
        temp = []
        for color, count in col.items():
            rgb = next(k for k, v in color_mapping.items() if v == color)
            temp.append((color, count, rgb))
        column_result.append(temp)

    # 🔥 HTML 템플릿으로 전달
    return render_template(
        "result.html",
        total=total_result,
        columns=column_result
    )

if __name__ == '__main__':
    app.run(debug=True, port=5001)