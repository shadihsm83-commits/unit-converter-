from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# --- دیکشنری مرکزی برای تمام توابع تبدیل (بسیار بهینه و تمیز) ---
CONVERSION_FUNCTIONS = {
    # تبدیل‌های دما
    ('C', 'F'): lambda c: (c * 9/5) + 32,
    ('F', 'C'): lambda f: (f - 32) * 5/9,

    # تبدیل‌های طول
    ('M', 'KM'): lambda m: m / 1000,
    ('KM', 'M'): lambda km: km * 1000,
    ('IN', 'CM'): lambda inch: inch * 2.54,
    ('CM', 'IN'): lambda cm: cm / 2.54,
    ('M', 'CM'): lambda m: m * 100,
    ('CM', 'M'): lambda cm: cm / 100,
}

# --- قدم ۲: اضافه کردن این روت برای نمایش صفحه اصلی وب ---
@app.route('/')
def home():
    """این تابع، فایل index.html را به کاربر نمایش می‌دهد."""
    return render_template('index.html')


# --- این روت، همان API قبلی ماست که محاسبات را انجام می‌دهد ---
@app.route('/convert', methods=['GET'])
def convert_api():
    """این تابع محاسبات تبدیل واحد را انجام می‌دهد و نتیجه را به صورت JSON برمی‌گرداند."""
    try:
        value_str = request.args.get('value')
        source_unit = request.args.get('source_unit')
        dest_unit = request.args.get('dest_unit')

        if not all([value_str, source_unit, dest_unit]):
            raise ValueError("Missing required parameters.")

        value = float(value_str)
        source_unit = source_unit.upper()
        dest_unit = dest_unit.upper()

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid or missing input parameters."}), 400

    conversion_key = (source_unit, dest_unit)
    converter_function = CONVERSION_FUNCTIONS.get(conversion_key)

    if converter_function is None:
        return jsonify({"error": f"Conversion from '{source_unit}' to '{dest_unit}' is not supported."}), 400

    try:
        result = converter_function(value)
        
        response_data = {
            "input_value": value,
            "input_unit": source_unit,
            "output_value": round(result, 4),
            "output_unit": dest_unit
        }
        return jsonify(response_data)

    except Exception as e:
        return jsonify({"error": f"Calculation error: {e}"}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True) # debug=True به ما در پیدا کردن خطاها کمک می‌کند