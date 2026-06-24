from PIL import ImageFont


class TextHandler:
    _font_cache = {}

    @staticmethod
    def get_pil_text_width(text, font_size, font_name):
        key = (font_name, font_size)
        if key not in TextHandler._font_cache:
            TextHandler._font_cache[key] = ImageFont.truetype(font_name, font_size)
        font = TextHandler._font_cache[key]
        return font.getlength(text)
