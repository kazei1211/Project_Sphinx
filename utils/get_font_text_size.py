from PIL import ImageFont


class GetFontTextSize:
    @staticmethod
    def get_pil_text_width(text, font_size, font_name):
        font = ImageFont.truetype(font_name, font_size)
        width = font.getlength(text)
        return width
